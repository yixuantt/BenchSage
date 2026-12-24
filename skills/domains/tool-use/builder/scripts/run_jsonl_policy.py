"""Host diagnostic JSONL transport; not a filesystem or resource sandbox.

The caller owns reset, strict tool/finish schemas, visibility and grading. This
adapter emits execution evidence, never a reward or an admission verdict.
"""
import copy
import json
import os
import selectors
import signal
import subprocess
import time
from pathlib import Path


def run_policy(argv, observation, validate_call, execute, validate_finish,
               output_dir, *, cwd=None, max_calls=20, wall_seconds=5,
               max_line_bytes=65536, max_output_bytes=1048576):
    """Run one policy from a fresh output directory using caller-reset state.

    Validators return bool; exceptions in validators/execute are harness errors.
    A participant exception/nonzero exit is candidate-owned execution failure.
    ``argv`` can be a validated sandbox launcher; this module supplies none.
    """
    if not argv or isinstance(argv, str) or any(not isinstance(x, str) for x in argv):
        raise ValueError('argv must be a nonempty sequence of strings')
    if max_calls < 0 or wall_seconds <= 0 or max_line_bytes <= 0 or max_output_bytes <= 0:
        raise ValueError('invalid frozen execution limits')
    output = Path(output_dir); output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic(); proc = None; selector = selectors.DefaultSelector()
    phase = 'adapter_setup'; pending_input = bytearray()
    result = {'participant_status': 'empty', 'failure_class': 'invalid_submission',
              'finish': None, 'exit': None, 'tool_attempts': 0, 'events': [],
              'grader_status': 'not_run', 'error': None, 'error_owner': None, 'stdout_truncated': False,
              'filesystem_isolation': 'not_established_by_this_adapter'}
    stdout = bytearray(); stderr = bytearray(); buffer = bytearray()

    def fail(status, failure, reason):
        result.update(participant_status=status, failure_class=failure, error=reason,
                      error_owner=phase if failure=='harness_error' else 'participant')

    def checked_call(message):
        nonlocal phase
        phase='validator'; value=validate_call(message); phase='adapter_transport'
        return value

    def checked_finish(message):
        nonlocal phase
        phase='validator'; value=validate_finish(message); phase='adapter_transport'
        return value

    def stop():
        if proc is not None and proc.poll() is None:
            try:
                if os.name == 'posix': os.killpg(proc.pid, signal.SIGKILL)
                else: proc.kill()
            except ProcessLookupError:
                pass

    try:
        phase = 'adapter_launch'
        proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=True)
        selector.register(proc.stdout, selectors.EVENT_READ, 'stdout')
        selector.register(proc.stderr, selectors.EVENT_READ, 'stderr')
        phase = 'adapter_transport'
        os.set_blocking(proc.stdin.fileno(), False)
        pending_input.extend((json.dumps(observation)+'\n').encode())
        selector.register(proc.stdin, selectors.EVENT_WRITE, 'stdin')
        done = False
        while not done and selector.get_map():
            remaining = wall_seconds-(time.monotonic()-started)
            if remaining <= 0:
                fail('timeout', 'timeout', 'participant wall deadline exceeded'); break
            ready = selector.select(remaining)
            if not ready:
                fail('timeout', 'timeout', 'participant wall deadline exceeded'); break
            for key, _ in ready:
                if key.data == 'stdin':
                    try:
                        written=os.write(key.fileobj.fileno(),pending_input)
                        del pending_input[:written]
                    except BlockingIOError:
                        continue
                    except BrokenPipeError:
                        # A no-action policy can exit before consuming observation.
                        # Preserve its actual exit/output rather than inventing a crash.
                        pending_input.clear()
                    if not pending_input:selector.unregister(key.fileobj)
                    continue
                chunk = os.read(key.fileobj.fileno(), 65536)
                if not chunk:
                    selector.unregister(key.fileobj); continue
                capture = stdout if key.data == 'stdout' else stderr
                room = max_output_bytes-len(stdout)-len(stderr)
                capture.extend(chunk[:max(0, room)])
                if len(chunk) > room:
                    result['stdout_truncated'] = True
                    fail('invalid', 'invalid_submission', 'declared output-byte cap exceeded'); done=True; break
                if key.data == 'stderr': continue
                buffer.extend(chunk)
                while b'\n' in buffer:
                    line, _, rest = buffer.partition(b'\n'); buffer = bytearray(rest)
                    if len(line)>max_line_bytes:
                        fail('invalid','invalid_submission','protocol line exceeds declared cap');done=True;break
                    try: message=json.loads(line)
                    except (ValueError, UnicodeError):
                        fail('invalid','invalid_submission','malformed JSONL');done=True;break
                    if result['finish'] is not None:
                        fail('invalid','invalid_submission','output after finish');done=True;break
                    if isinstance(message,dict) and set(message)=={'finish'}:
                        if not isinstance(message['finish'],dict) or checked_finish(message['finish']) is not True:
                            fail('invalid','invalid_submission','invalid finish schema');done=True;break
                        result.update(finish=message['finish'],participant_status='completed',failure_class=None)
                        continue
                    result['tool_attempts']+=1
                    if result['tool_attempts']>max_calls:
                        fail('timeout','timeout','participant action budget exceeded');done=True;break
                    shaped=(isinstance(message,dict) and set(message)=={'tool','arguments'}
                            and isinstance(message['tool'],str) and isinstance(message['arguments'],dict))
                    if not shaped or checked_call(message) is not True:
                        fail('invalid','invalid_submission','invalid tool schema');done=True;break
                    recorded_call=copy.deepcopy(message)
                    phase='executor'
                    reply=execute(message)
                    phase='adapter_transport'
                    result['events'].append({'call':recorded_call,'result':copy.deepcopy(reply)})
                    pending_input.extend((json.dumps(reply)+'\n').encode())
                    if proc.stdin not in [key.fileobj for key in selector.get_map().values()]:
                        selector.register(proc.stdin, selectors.EVENT_WRITE, 'stdin')
                    result.update(participant_status='unfinished',failure_class='agent_failure')
                if done:break
                if len(buffer)>max_line_bytes:
                    fail('invalid','invalid_submission','protocol line exceeds declared cap');done=True;break
        if buffer and not done and result['participant_status']!='timeout':
            fail('invalid','invalid_submission','unterminated JSONL line')
        if result['participant_status'] in ('invalid','timeout','crash'):stop()
        try:
            result['exit']=proc.wait(timeout=max(.01,wall_seconds-(time.monotonic()-started)))
        except subprocess.TimeoutExpired:
            fail('timeout','timeout','participant did not terminate');stop();result['exit']=proc.wait()
        if result['exit'] and result['participant_status'] not in ('invalid','timeout','crash'):
            fail('crash','agent_failure',f"participant exited {result['exit']}")
    except Exception as exc:
        fail('harness_error','harness_error',f'{type(exc).__name__}: {exc}');stop()
        if proc is not None:result['exit']=proc.wait()
    finally:
        selector.close()
        if proc is not None:
            for stream in (proc.stdin,proc.stdout,proc.stderr):
                if stream is not None:
                    try:stream.close()
                    except BrokenPipeError:pass
        result['wall_seconds']=time.monotonic()-started
        (output/'participant.stdout').write_bytes(stdout)
        (output/'participant.stderr').write_bytes(stderr)
        (output/'transport.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

"""Delete only remote sessions recorded by this local workshop."""
import time
from openai import ConflictError, NotFoundError


def cleanup_sessions(client, session_ids, report=print, pause=time.sleep):
    remaining=[]
    for session_id in dict.fromkeys(session_ids):
        try:
            try:
                client.beta.agents.sessions.delete(session_id)
            except ConflictError:
                # Closing a stream does not cancel a still-running remote turn.
                client.beta.agents.sessions.events.create(
                    session_id,events=[{'type':'agent.session.input.cancel'}])
                for attempt in range(6):
                    pause(2)
                    try:
                        client.beta.agents.sessions.delete(session_id)
                        break
                    except ConflictError:
                        if attempt==5:raise
        except NotFoundError:
            pass  # Already deleted: cleanup is safe to repeat.
        except Exception as error:
            remaining.append(session_id)
            report(type(error).__name__+': one session remains; rerun cleanup-managed.')
    return remaining

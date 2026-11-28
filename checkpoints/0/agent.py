"""Start here. Demo 1 replaces respond with a real model call."""
def respond(text, history, root, customer, session, emit, instructions):
    # TODO: call the model, emit its answer and return the conversation.
    emit({'type':'answer','text':'Starter is running. No model call yet. Follow the first live demo to connect the model.'})
    return history

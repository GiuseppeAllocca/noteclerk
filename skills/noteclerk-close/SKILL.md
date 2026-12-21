---
name: noteclerk-close
description: Closes a work session in a vault set up with noteclerk, bringing trackers, logs and the Dashboard up to date after the user approves one plan. Use it whenever the user signals they are done in their noteclerk vault, even in passing at the end of a message ("that's it for today", "I'm done", "let's stop here", "close the session").
license: MIT
---

# Close the session

The procedure is part of the **noteclerk** skill, so that it exists in one place only.

1. Load the noteclerk skill and find the schema as its section 1 says. If this folder has no noteclerk schema, say in one line that there is nothing to close here and stop, without offering anything else.
2. Follow its section "Closing a session" from start to end. Being called by name counts as the request to close, but the plan still needs the user's approval before anything is written.

If the noteclerk skill is not installed, say so, point to https://github.com/GiuseppeAllocca/noteclerk and stop: do not improvise the procedure.

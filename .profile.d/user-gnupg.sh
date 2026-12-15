#!/bin/bash

# Check if functions are loaded and if required executables are available.
type -p path.which || return
path.which gpg-connect-agent,gpgconf,grep,tty || return

# Tell pinentry which terminal to use.
export GPG_TTY="$(tty)"

# In tmux, use the SSH state of the last attach, not of the pane.
GPG_SSH_CONNECTION="$SSH_CONNECTION"
if [[ -n "$TMUX" ]]; then
  GPG_SSH_CONNECTION="$(tmux show-environment SSH_CONNECTION 2>/dev/null | grep -v '^-')"
fi

# Use the agent for SSH (enable-ssh-support in gpg-agent.conf).
export SSH_AUTH_SOCK="$(gpgconf --list-dirs agent-ssh-socket)"

if [[ -n "$GPG_SSH_CONNECTION" ]]; then
  # Remote: tell the pinentry wrapper to prompt in this terminal.
  export PINENTRY_USER_DATA=tty
else
  unset PINENTRY_USER_DATA
fi

# Make this terminal the default for prompts without a tty (ssh).
gpg-connect-agent updatestartuptty /bye > /dev/null

# Unset temporary variables.
unset GPG_SSH_CONNECTION

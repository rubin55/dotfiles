#!/bin/bash

# Check if functions are loaded and if required executables are available.
type -p path.which || return
path.which agy || return

# Add completion support to bash, generated on first use. This loads
# before user-scripts.sh, so agy-util.py is not on PATH yet here.
_agy_util_load() {
  path.which agy-util.py || return
  source <(agy-util.py completion)
  complete -F _agy_util agy-util
  _agy_util
}
complete -F _agy_util_load agy-util.py agy-util

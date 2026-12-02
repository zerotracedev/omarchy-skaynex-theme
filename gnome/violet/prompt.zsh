# Skaynex Violet prompt for powerlevel10k, plus shell colours.
#
# Sourced after ~/.p10k.zsh; it only changes the look. Layout:
#
#   ╭─  󰣇  ~/projects/skaynex   main ✓ ───────────────  2s   21:04 ─╮
#   ╰─ ❯
#
# Rounded segments joined into one strip, a hairline frame, and a transient
# prompt so finished commands keep only `❯` in the scrollback.

if (( $+functions[p10k] )) || [[ -n $POWERLEVEL9K_MODE ]]; then
  typeset -g POWERLEVEL9K_LEFT_PROMPT_ELEMENTS=(os_icon dir vcs newline prompt_char)
  (( ${POWERLEVEL9K_RIGHT_PROMPT_ELEMENTS[(I)time]} )) || {
    integer insert_at=${POWERLEVEL9K_RIGHT_PROMPT_ELEMENTS[(i)newline]}
    POWERLEVEL9K_RIGHT_PROMPT_ELEMENTS[insert_at,insert_at-1]=(time)
  }
  typeset -g POWERLEVEL9K_PROMPT_ADD_NEWLINE=true
  typeset -g POWERLEVEL9K_TRANSIENT_PROMPT=always
  typeset -g POWERLEVEL9K_ICON_PADDING=moderate
  typeset -g POWERLEVEL9K_TIME_FORMAT='%D{%H:%M}'

  # Segments: one strip with rounded ends.
  typeset -g POWERLEVEL9K_BACKGROUND='#11141c'
  typeset -g POWERLEVEL9K_LEFT_SEGMENT_SEPARATOR=$''
  typeset -g POWERLEVEL9K_RIGHT_SEGMENT_SEPARATOR=$''
  typeset -g POWERLEVEL9K_{LEFT,RIGHT}_SUBSEGMENT_SEPARATOR=' '
  typeset -g POWERLEVEL9K_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=$''
  typeset -g POWERLEVEL9K_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=$''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_FIRST_SEGMENT_START_SYMBOL=$''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_LAST_SEGMENT_END_SYMBOL=$''

  # Hairline frame.
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_PREFIX='%F{#232836}╭─'
  typeset -g POWERLEVEL9K_MULTILINE_NEWLINE_PROMPT_PREFIX='%F{#232836}├─'
  typeset -g POWERLEVEL9K_MULTILINE_LAST_PROMPT_PREFIX='%F{#232836}╰─'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_SUFFIX='%F{#232836}─╮'
  typeset -g POWERLEVEL9K_MULTILINE_NEWLINE_PROMPT_SUFFIX='%F{#232836}─┤'
  typeset -g POWERLEVEL9K_MULTILINE_LAST_PROMPT_SUFFIX='%F{#232836}─╯'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_CHAR='─'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_FOREGROUND='#181c26'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_BACKGROUND=

  # The signal opens the strip.
  typeset -g POWERLEVEL9K_OS_ICON_BACKGROUND='#9b7bff'
  typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND='#ffffff'

  typeset -g POWERLEVEL9K_DIR_BACKGROUND='#181c26'
  typeset -g POWERLEVEL9K_DIR_FOREGROUND='#e8ebf3'
  typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND='#606a80'
  typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND='#ffffff'
  typeset -g POWERLEVEL9K_DIR_ANCHOR_BOLD=true

  typeset -g POWERLEVEL9K_VCS_{CLEAN,MODIFIED,UNTRACKED,CONFLICTED,LOADING}_BACKGROUND='#11141c'
  typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND='#3ee6a0'
  typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND='#4fdcf0'
  typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND='#ffcf6b'
  typeset -g POWERLEVEL9K_VCS_CONFLICTED_FOREGROUND='#9b7bff'
  typeset -g POWERLEVEL9K_VCS_LOADING_FOREGROUND='#606a80'

  typeset -g POWERLEVEL9K_STATUS_{OK,OK_PIPE}_FOREGROUND='#3ee6a0'
  typeset -g POWERLEVEL9K_STATUS_{ERROR,ERROR_SIGNAL,ERROR_PIPE}_FOREGROUND='#9b7bff'
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_FOREGROUND='#ffcf6b'
  typeset -g POWERLEVEL9K_BACKGROUND_JOBS_FOREGROUND='#b48cff'
  typeset -g POWERLEVEL9K_TIME_BACKGROUND='#181c26'
  typeset -g POWERLEVEL9K_TIME_FOREGROUND='#9aa3b8'
  typeset -g POWERLEVEL9K_CONTEXT_FOREGROUND='#9aa3b8'
  typeset -g POWERLEVEL9K_CONTEXT_ROOT_FOREGROUND='#ff9a5c'
  typeset -g POWERLEVEL9K_NODE_VERSION_FOREGROUND='#3ee6a0'
  typeset -g POWERLEVEL9K_{VIRTUALENV,PYENV}_FOREGROUND='#62a8ff'

  # Prompt symbol: no segment, just the signal.
  typeset -g POWERLEVEL9K_PROMPT_CHAR_BACKGROUND=
  typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#9b7bff'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#ffcf6b'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=
fi

# zsh-autosuggestions
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#606a80'

# zsh-syntax-highlighting
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[command]='fg=#e8ebf3,bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=#e8ebf3,bold'
ZSH_HIGHLIGHT_STYLES[alias]='fg=#e8ebf3,bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=#e8ebf3,bold'
ZSH_HIGHLIGHT_STYLES[precommand]='fg=#c7b6ff,italic'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#9b7bff,underline'
ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=#b48cff'
ZSH_HIGHLIGHT_STYLES[path]='fg=#e8ebf3,underline'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#ffcf6b'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#ffcf6b'
ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=#62a8ff'
ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=#62a8ff'
ZSH_HIGHLIGHT_STYLES[redirection]='fg=#9b7bff'
ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=#9b7bff'
ZSH_HIGHLIGHT_STYLES[comment]='fg=#606a80,italic'

# eza: icons and theme colours, once eza is installed.
if (( $+commands[eza] )); then
  export EZA_COLORS='di=38;2;232;235;243;1:ex=38;2;62;230;160:ln=38;2;79;220;240:da=38;2;96;106;128:uu=38;2;154;163;184:sn=38;2;232;235;243:sb=38;2;96;106;128:ga=38;2;62;230;160:gm=38;2;255;207;107:gd=38;2;155;123;255'
  alias ls='eza --icons=auto --group-directories-first'
  alias ll='eza -l --icons=auto --group-directories-first --git --time-style=relative'
  alias la='eza -la --icons=auto --group-directories-first --git --time-style=relative'
  alias lt='eza --tree --level=2 --icons=auto --group-directories-first'
fi

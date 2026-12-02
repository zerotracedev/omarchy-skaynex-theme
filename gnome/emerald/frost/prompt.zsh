# Skaynex Emerald prompt for powerlevel10k, plus shell colours.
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
  typeset -g POWERLEVEL9K_BACKGROUND='#ffffff'
  typeset -g POWERLEVEL9K_LEFT_SEGMENT_SEPARATOR=$''
  typeset -g POWERLEVEL9K_RIGHT_SEGMENT_SEPARATOR=$''
  typeset -g POWERLEVEL9K_{LEFT,RIGHT}_SUBSEGMENT_SEPARATOR=' '
  typeset -g POWERLEVEL9K_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=$''
  typeset -g POWERLEVEL9K_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=$''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_FIRST_SEGMENT_START_SYMBOL=$''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_LAST_SEGMENT_END_SYMBOL=$''

  # Hairline frame.
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_PREFIX='%F{#cdd3de}╭─'
  typeset -g POWERLEVEL9K_MULTILINE_NEWLINE_PROMPT_PREFIX='%F{#cdd3de}├─'
  typeset -g POWERLEVEL9K_MULTILINE_LAST_PROMPT_PREFIX='%F{#cdd3de}╰─'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_SUFFIX='%F{#cdd3de}─╮'
  typeset -g POWERLEVEL9K_MULTILINE_NEWLINE_PROMPT_SUFFIX='%F{#cdd3de}─┤'
  typeset -g POWERLEVEL9K_MULTILINE_LAST_PROMPT_SUFFIX='%F{#cdd3de}─╯'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_CHAR='─'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_FOREGROUND='#e3e7ef'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_BACKGROUND=

  # The signal opens the strip.
  typeset -g POWERLEVEL9K_OS_ICON_BACKGROUND='#0f7c56'
  typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND='#ffffff'

  typeset -g POWERLEVEL9K_DIR_BACKGROUND='#e3e7ef'
  typeset -g POWERLEVEL9K_DIR_FOREGROUND='#151922'
  typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND='#8a93a6'
  typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND='#05070b'
  typeset -g POWERLEVEL9K_DIR_ANCHOR_BOLD=true

  typeset -g POWERLEVEL9K_VCS_{CLEAN,MODIFIED,UNTRACKED,CONFLICTED,LOADING}_BACKGROUND='#ffffff'
  typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND='#108459'
  typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND='#007f99'
  typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND='#a36800'
  typeset -g POWERLEVEL9K_VCS_CONFLICTED_FOREGROUND='#0f7c56'
  typeset -g POWERLEVEL9K_VCS_LOADING_FOREGROUND='#8a93a6'

  typeset -g POWERLEVEL9K_STATUS_{OK,OK_PIPE}_FOREGROUND='#108459'
  typeset -g POWERLEVEL9K_STATUS_{ERROR,ERROR_SIGNAL,ERROR_PIPE}_FOREGROUND='#0f7c56'
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_FOREGROUND='#a36800'
  typeset -g POWERLEVEL9K_BACKGROUND_JOBS_FOREGROUND='#7b45d6'
  typeset -g POWERLEVEL9K_TIME_BACKGROUND='#e3e7ef'
  typeset -g POWERLEVEL9K_TIME_FOREGROUND='#545d70'
  typeset -g POWERLEVEL9K_CONTEXT_FOREGROUND='#545d70'
  typeset -g POWERLEVEL9K_CONTEXT_ROOT_FOREGROUND='#c2501c'
  typeset -g POWERLEVEL9K_NODE_VERSION_FOREGROUND='#108459'
  typeset -g POWERLEVEL9K_{VIRTUALENV,PYENV}_FOREGROUND='#1f63d1'

  # Prompt symbol: no segment, just the signal.
  typeset -g POWERLEVEL9K_PROMPT_CHAR_BACKGROUND=
  typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#0f7c56'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#a36800'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=
fi

# zsh-autosuggestions
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#8a93a6'

# zsh-syntax-highlighting
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[command]='fg=#151922,bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=#151922,bold'
ZSH_HIGHLIGHT_STYLES[alias]='fg=#151922,bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=#151922,bold'
ZSH_HIGHLIGHT_STYLES[precommand]='fg=#0b5c40,italic'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#0f7c56,underline'
ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=#7b45d6'
ZSH_HIGHLIGHT_STYLES[path]='fg=#151922,underline'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#a36800'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#a36800'
ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=#1f63d1'
ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=#1f63d1'
ZSH_HIGHLIGHT_STYLES[redirection]='fg=#0f7c56'
ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=#0f7c56'
ZSH_HIGHLIGHT_STYLES[comment]='fg=#8a93a6,italic'

# eza: icons and theme colours, once eza is installed.
if (( $+commands[eza] )); then
  export EZA_COLORS='di=38;2;21;25;34;1:ex=38;2;16;132;89:ln=38;2;0;127;153:da=38;2;138;147;166:uu=38;2;84;93;112:sn=38;2;21;25;34:sb=38;2;138;147;166:ga=38;2;16;132;89:gm=38;2;163;104;0:gd=38;2;15;124;86'
  alias ls='eza --icons=auto --group-directories-first'
  alias ll='eza -l --icons=auto --group-directories-first --git --time-style=relative'
  alias la='eza -la --icons=auto --group-directories-first --git --time-style=relative'
  alias lt='eza --tree --level=2 --icons=auto --group-directories-first'
fi

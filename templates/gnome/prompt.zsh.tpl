# Skaynex @{title} prompt for powerlevel10k, plus shell colours.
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
  typeset -g POWERLEVEL9K_BACKGROUND='@{raised}'
  typeset -g POWERLEVEL9K_LEFT_SEGMENT_SEPARATOR=$''
  typeset -g POWERLEVEL9K_RIGHT_SEGMENT_SEPARATOR=$''
  typeset -g POWERLEVEL9K_{LEFT,RIGHT}_SUBSEGMENT_SEPARATOR=' '
  typeset -g POWERLEVEL9K_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=$''
  typeset -g POWERLEVEL9K_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=$''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_FIRST_SEGMENT_START_SYMBOL=$''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_LAST_SEGMENT_END_SYMBOL=$''

  # Hairline frame.
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_PREFIX='%F{@{line}}╭─'
  typeset -g POWERLEVEL9K_MULTILINE_NEWLINE_PROMPT_PREFIX='%F{@{line}}├─'
  typeset -g POWERLEVEL9K_MULTILINE_LAST_PROMPT_PREFIX='%F{@{line}}╰─'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_SUFFIX='%F{@{line}}─╮'
  typeset -g POWERLEVEL9K_MULTILINE_NEWLINE_PROMPT_SUFFIX='%F{@{line}}─┤'
  typeset -g POWERLEVEL9K_MULTILINE_LAST_PROMPT_SUFFIX='%F{@{line}}─╯'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_CHAR='─'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_FOREGROUND='@{overlay}'
  typeset -g POWERLEVEL9K_MULTILINE_FIRST_PROMPT_GAP_BACKGROUND=

  # The signal opens the strip.
  typeset -g POWERLEVEL9K_OS_ICON_BACKGROUND='@{primary}'
  typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND='#ffffff'

  typeset -g POWERLEVEL9K_DIR_BACKGROUND='@{overlay}'
  typeset -g POWERLEVEL9K_DIR_FOREGROUND='@{text}'
  typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND='@{muted}'
  typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND='@{bright}'
  typeset -g POWERLEVEL9K_DIR_ANCHOR_BOLD=true

  typeset -g POWERLEVEL9K_VCS_{CLEAN,MODIFIED,UNTRACKED,CONFLICTED,LOADING}_BACKGROUND='@{raised}'
  typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND='@{green}'
  typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND='@{cyan}'
  typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND='@{yellow}'
  typeset -g POWERLEVEL9K_VCS_CONFLICTED_FOREGROUND='@{primary}'
  typeset -g POWERLEVEL9K_VCS_LOADING_FOREGROUND='@{muted}'

  typeset -g POWERLEVEL9K_STATUS_{OK,OK_PIPE}_FOREGROUND='@{green}'
  typeset -g POWERLEVEL9K_STATUS_{ERROR,ERROR_SIGNAL,ERROR_PIPE}_FOREGROUND='@{primary}'
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_FOREGROUND='@{yellow}'
  typeset -g POWERLEVEL9K_BACKGROUND_JOBS_FOREGROUND='@{magenta}'
  typeset -g POWERLEVEL9K_TIME_BACKGROUND='@{overlay}'
  typeset -g POWERLEVEL9K_TIME_FOREGROUND='@{subtle}'
  typeset -g POWERLEVEL9K_CONTEXT_FOREGROUND='@{subtle}'
  typeset -g POWERLEVEL9K_CONTEXT_ROOT_FOREGROUND='@{orange}'
  typeset -g POWERLEVEL9K_NODE_VERSION_FOREGROUND='@{green}'
  typeset -g POWERLEVEL9K_{VIRTUALENV,PYENV}_FOREGROUND='@{blue}'

  # Prompt symbol: no segment, just the signal.
  typeset -g POWERLEVEL9K_PROMPT_CHAR_BACKGROUND=
  typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='@{primary}'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='@{yellow}'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=
fi

# zsh-autosuggestions
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=@{muted}'

# zsh-syntax-highlighting
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[command]='fg=@{text},bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=@{text},bold'
ZSH_HIGHLIGHT_STYLES[alias]='fg=@{text},bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=@{text},bold'
ZSH_HIGHLIGHT_STYLES[precommand]='fg=@{soft},italic'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=@{primary},underline'
ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=@{magenta}'
ZSH_HIGHLIGHT_STYLES[path]='fg=@{text},underline'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=@{yellow}'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=@{yellow}'
ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=@{blue}'
ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=@{blue}'
ZSH_HIGHLIGHT_STYLES[redirection]='fg=@{primary}'
ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=@{primary}'
ZSH_HIGHLIGHT_STYLES[comment]='fg=@{muted},italic'

# eza: icons and theme colours, once eza is installed.
if (( $+commands[eza] )); then
  export EZA_COLORS='di=38;2;@{text_rgb};1:ex=38;2;@{green_rgb}:ln=38;2;@{cyan_rgb}:da=38;2;@{muted_rgb}:uu=38;2;@{subtle_rgb}:sn=38;2;@{text_rgb}:sb=38;2;@{muted_rgb}:ga=38;2;@{green_rgb}:gm=38;2;@{yellow_rgb}:gd=38;2;@{primary_rgb}'
  alias ls='eza --icons=auto --group-directories-first'
  alias ll='eza -l --icons=auto --group-directories-first --git --time-style=relative'
  alias la='eza -la --icons=auto --group-directories-first --git --time-style=relative'
  alias lt='eza --tree --level=2 --icons=auto --group-directories-first'
fi

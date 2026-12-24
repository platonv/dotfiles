-- herdr-nvim: comment code like a review and send it to a herdr agent pane.
-- Only the Lua half; the sidebar/picker is the herdr TUI plugin (chmarax.herdr-nvim).
--   <leader>ac comment line/selection   <leader>al list   <leader>as paste into agent
--   <leader>aS submit to agent          <leader>ai insert path:line ref
vim.pack.add { 'https://github.com/ChmaraX/herdr-nvim' }

require('herdr-nvim').setup {}

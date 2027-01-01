import logging

from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

import memory.main
from memory.main import equip_sell_row
import memory.equipment
import menu_grid
import vars
import xbox
from players import Auron, Rikku, Tidus, Wakka, Yuna, Lulu
from memory.sphere_grid import cursor_current_node
from menu import (
    grid_up,
    grid_down,
    grid_left,
    grid_right,
    await_move,
    await_use,
    await_quit_sg,
    open_grid
)

game_vars = vars.vars_handle()

FFXC = xbox.controller_handle()

logger = logging.getLogger(__name__)


def post_cactuar_move():
    open_grid(character=1)
    menu_grid.use_first()
    menu_grid.sel_sphere("friend", "none", coords=[-396,-582])
    menu_grid.use_and_quit()
    memory.main.close_menu()

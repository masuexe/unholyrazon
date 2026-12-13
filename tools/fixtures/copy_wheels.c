// Feed the real snapshot and drawing functions two preloaded metadata rows.
#define UHFW_FAIL -1
#define UHFW_BAR_BLACK "Crayon8"
#define UHFW_ROUTE_NONE 0
#define StrLen strlen
int uhfw_route, uhfw_cancel, WHEEL_GROUPS;
int amount = 2, capacity, held = 1;
int bars, paints, items, selections, cancels;
str route, base;

int UHFW_QwantCacheFind(str wep);
int UHFW_NegaCacheFind(str wep);
int UHFW_QwantCacheWep(str wep) { return UHFW_QwantCacheFind(wep); }
int UHFW_NegaCacheWep(str wep) { return UHFW_NegaCacheFind(wep); }
int CheckInventory(str actor) {
    if (!strcmp(actor, "Ammo")) return amount;
    if (!strcmp(actor, "Copy")) return held;
    assert(!strcmp(actor, base));
    return 1;
}
int GetAmmoCapacity(str actor) { assert(!strcmp(actor, "Ammo")); return capacity; }
int ACS_NamedExecuteWithResult(str name, int kind) {
    assert(!strcmp(name, "uh_copykind_count") && kind == 2);
    return 1;
}
str UHFW_QwantActor(int index) { assert(!index); return "Copy"; }
bool UHFW_PlayerOk(void) { return true; }
bool UHFW_IsPlainQwant(void) { return true; }
bool UHFW_IsPlainNegaMan(void) { return true; }
void UHFW_DoCancel(void) { cancels++; }
str UHFW_Pal(int color) { return color == 4 ? "Light" : "Dark"; }
void emptyWheel(void) { paints++; items = 0; }
void UHFW_SubmitSelect(str wep, str script) {
    assert(!strcmp(wep, "Copy") && !strcmp(script, route));
    selections++;
}
void UHFW_UpdateBarsForItem(int i, int a, int m, int a2, int m2) {
    assert(i == 1 && a == amount && m == 28 && !a2 && !m2);
    bars++;
}
void UHFW_AddWheelItemEntry(str actor, int group, str icon, str tag, int ammo, int max,
                            str cyan, str blue, int ammo2, int max2, str cyan2, str blue2, int enabled) {
    assert(!ammo2 && !max2 && !strcmp(cyan2, UHFW_BAR_BLACK) && !strcmp(blue2, UHFW_BAR_BLACK));
    assert(!strcmp(cyan, "Light") && !strcmp(blue, "Dark"));
    if (items++ == 0) {
        assert(!strcmp(actor, base) && !group && !max && !ammo && enabled);
        assert(!strcmp(tag, "BaseTag") && !strcmp(icon, "BaseIcon"));
    } else {
        assert(!strcmp(actor, "Copy") && group == 3 && enabled == held);
        assert(!strcmp(tag, "Tag") && !strcmp(icon, "Icon"));
        assert(ammo == amount && max == (capacity ? capacity : 28));
    }
}

/* ACS */

void check_wheel(void (*clear)(void), void (*push)(str,int), int (*find)(str),
                 void (*paint)(void), void (*tick)(void), void (*select_item)(int)) {
    paints = bars = selections = cancels = capacity = 0;
    amount = 2;
    held = 1;
    clear();
    push(base, 0);
    push("Copy", 3);
    assert(find("copy") == 1);
    paint();
    assert(items == 2);
    select_item(1);
    assert(selections == 1);
    amount++;
    tick();
    assert(paints == 1 && bars == 1);
    capacity = 99;
    tick();
    assert(paints == 2 && bars == 1 && items == 2);
    held = 0;
    tick();
    select_item(1);
    assert(selections == 1);
    clear();
    assert(find("Copy") == UHFW_FAIL);
    select_item(1);
    assert(selections == 1);
}

int main(void) {
    uhqw_cn = uhnega_cn = 2;
    for (int i = 0; i < 2; i++) {
        uhqw_ctag[i] = uhnega_ctag[i] = i ? "BaseTag" : "Tag";
        uhqw_cicon[i] = uhnega_cicon[i] = i ? "BaseIcon" : "Icon";
        uhqw_cammo[i] = uhnega_cammo1[i] = i ? "" : "Ammo";
        uhqw_cmax[i] = uhnega_cmax1[i] = i ? 0 : 28;
        uhqw_ccyan[i] = 4;
        uhqw_cblue[i] = 77;
        uhnega_ccyan1[i] = "Light";
        uhnega_cblue1[i] = "Dark";
    }
    uhqw_cwep[0] = uhnega_cwep[0] = "Copy";
    uhqw_cwep[1] = base = "Qwant_W";
    route = "uh_qw_sel_sv";
    check_wheel(UHFW_QwantSnapClear, UHFW_QwantSnapPush, UHFW_QwantSnapFind,
                UHFW_QwantPaintItems, UHFW_QwantTick, UHFW_QwantSelect);
    assert(cancels == 1 && paints == 2);
    uhnega_cwep[1] = base = "NegaMan_W";
    route = "uh_nega_sel_sv";
    check_wheel(UHFW_NegaSnapClear, UHFW_NegaSnapPush, UHFW_NegaSnapFind,
                UHFW_NegaPaintItems, UHFW_NegaTick, UHFW_NegaSelect);
    assert(!cancels && paints == 3);
    return 0;
}

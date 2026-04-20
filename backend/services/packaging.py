from dataclasses import dataclass

from backend.schemas import PackagingResult


@dataclass
class Container:
    name: str
    length_cm: float
    width_cm: float
    height_cm: float
    max_weight_kg: float


DEFAULT_PALLETS = [
    Container("Europalette", 120.0, 80.0, 180.0, 1500.0),
    Container("Industriepalette", 120.0, 100.0, 180.0, 2000.0),
    Container("US-Palette", 120.0, 120.0, 180.0, 2000.0),
]

DEFAULT_CARTONS = [
    Container("Karton S", 30.0, 20.0, 15.0, 10.0),
    Container("Karton M", 40.0, 30.0, 30.0, 20.0),
    Container("Karton L", 60.0, 40.0, 40.0, 30.0),
]


def _fits_per_layer(
    item_l: float, item_w: float, pallet_l: float, pallet_w: float
) -> int:
    count_0 = int(pallet_l // item_l) * int(pallet_w // item_w)
    count_90 = int(pallet_l // item_w) * int(pallet_w // item_l)
    return max(count_0, count_90)


def _calc_items_in_container(
    item_l: float, item_w: float, item_h: float,
    item_weight: float,
    container: Container,
) -> int:
    per_layer = _fits_per_layer(item_l, item_w, container.length_cm, container.width_cm)
    if per_layer == 0:
        return 0
    layers = int(container.height_cm // item_h)
    max_by_weight = int(container.max_weight_kg // item_weight) if item_weight > 0 else layers * per_layer
    return min(per_layer * layers, max_by_weight)


def find_best_pallet(
    item_l: float, item_w: float, item_h: float, item_weight: float,
    pallets: list[Container] | None = None,
) -> tuple[Container, int]:
    pallets = pallets or DEFAULT_PALLETS
    best = None
    best_count = 0
    for p in pallets:
        count = _calc_items_in_container(item_l, item_w, item_h, item_weight, p)
        if count > best_count:
            best = p
            best_count = count
    if best is None:
        best = pallets[0]
        best_count = _calc_items_in_container(item_l, item_w, item_h, item_weight, pallets[0])
    return best, best_count


def find_best_carton(
    item_l: float, item_w: float, item_h: float, item_weight: float,
    cartons: list[Container] | None = None,
) -> tuple[Container, int]:
    cartons = cartons or DEFAULT_CARTONS
    best = None
    best_count = 0
    for c in cartons:
        count = _calc_items_in_container(item_l, item_w, item_h, item_weight, c)
        if count > best_count:
            best = c
            best_count = count
    if best is None:
        best = cartons[0]
        best_count = _calc_items_in_container(item_l, item_w, item_h, item_weight, cartons[0])
    return best, best_count


def calculate_packaging(
    item_l: float,
    item_w: float,
    item_h: float,
    item_weight: float,
    quantity: int,
    use_cartons: bool = False,
    pallets: list[Container] | None = None,
    cartons: list[Container] | None = None,
) -> PackagingResult:
    import math

    if use_cartons:
        carton, items_per_carton = find_best_carton(item_l, item_w, item_h, item_weight, cartons)
        if items_per_carton == 0:
            items_per_carton = 1
        num_cartons = math.ceil(quantity / items_per_carton)
        carton_weight = items_per_carton * item_weight

        pallet, cartons_per_pallet = find_best_pallet(
            carton.length_cm, carton.width_cm, carton.height_cm,
            carton_weight, pallets,
        )
        if cartons_per_pallet == 0:
            cartons_per_pallet = 1
        num_pallets = math.ceil(num_cartons / cartons_per_pallet)

        total_weight = quantity * item_weight
        total_volume = (
            num_pallets
            * (pallet.length_cm / 100)
            * (pallet.width_cm / 100)
            * (pallet.height_cm / 100)
        )

        return PackagingResult(
            pallets=num_pallets,
            pallet_type=pallet.name,
            cartons=num_cartons,
            items_per_pallet=cartons_per_pallet * items_per_carton,
            items_per_carton=items_per_carton,
            total_weight_kg=round(total_weight, 2),
            total_volume_m3=round(total_volume, 4),
            pallet_length_cm=pallet.length_cm,
            pallet_width_cm=pallet.width_cm,
            pallet_height_cm=pallet.height_cm,
        )

    pallet, items_per_pallet = find_best_pallet(item_l, item_w, item_h, item_weight, pallets)
    if items_per_pallet == 0:
        items_per_pallet = 1
    num_pallets = math.ceil(quantity / items_per_pallet)
    total_weight = quantity * item_weight
    total_volume = (
        num_pallets
        * (pallet.length_cm / 100)
        * (pallet.width_cm / 100)
        * (pallet.height_cm / 100)
    )

    return PackagingResult(
        pallets=num_pallets,
        pallet_type=pallet.name,
        cartons=0,
        items_per_pallet=items_per_pallet,
        total_weight_kg=round(total_weight, 2),
        total_volume_m3=round(total_volume, 4),
        pallet_length_cm=pallet.length_cm,
        pallet_width_cm=pallet.width_cm,
        pallet_height_cm=pallet.height_cm,
    )

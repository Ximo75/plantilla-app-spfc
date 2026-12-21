import pytest

from app.calculos import cockcroft_gault


def test_hombre_caso_conocido():
    # (140-60) x 70 / (72 x 1,0) = 77,8 mL/min
    assert cockcroft_gault(60, 70, 1.0, "H") == 77.8


def test_mujer_aplica_085():
    assert cockcroft_gault(60, 70, 1.0, "M") == round(77.777 * 0.85, 1)


@pytest.mark.parametrize("edad,peso,cr", [(0, 70, 1), (60, 0, 1), (60, 70, 0)])
def test_rechaza_valores_imposibles(edad, peso, cr):
    with pytest.raises(ValueError):
        cockcroft_gault(edad, peso, cr, "H")

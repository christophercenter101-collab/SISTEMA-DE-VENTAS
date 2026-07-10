from django.core.exceptions import ValidationError


def validate_cedula_ec(value):
    if not value.isdigit():
        raise ValidationError(
            'La cédula debe contener solo números.',
            code='caracteres_invalidos'
        )

    if len(value) not in (10, 13):
        raise ValidationError(
            'La cédula debe tener 10 dígitos o el RUC 13 dígitos.',
            code='longitud_invalida'
        )

    provincia = int(value[:2])
    if provincia < 1 or provincia > 24:
        raise ValidationError(
            f'Código de provincia inválido: {provincia}. Debe estar entre 01 y 24.',
            code='provincia_invalida'
        )

    tercer_digito = int(value[2])
    if tercer_digito >= 6:
        raise ValidationError(
            'El tercer dígito debe ser menor a 6 para personas naturales.',
            code='tercer_digito_invalido'
        )

    coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    total = 0
    for i in range(9):
        resultado = int(value[i]) * coeficientes[i]
        if resultado > 9:
            resultado -= 9
        total += resultado

    verificador = 10 - (total % 10)
    if verificador == 10:
        verificador = 0

    if verificador != int(value[9]):
        raise ValidationError(
            'Número de cédula inválido. El dígito verificador no coincide.',
            code='verificador_invalido'
        )

    return value

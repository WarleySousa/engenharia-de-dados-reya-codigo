-- Números de ponto flutuante são aproximados. Para dinheiro, use numeric.
SELECT 0.1::float8 + 0.2::float8 = 0.3::float8    AS com_float,
       0.1::numeric + 0.2::numeric = 0.3::numeric AS com_numeric;

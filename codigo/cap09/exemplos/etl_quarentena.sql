SELECT motivo, COUNT(*) AS linhas
FROM dw.quarentena
GROUP BY motivo
ORDER BY motivo;

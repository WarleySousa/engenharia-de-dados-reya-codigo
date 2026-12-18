SELECT nome, preco
FROM produtos
WHERE categoria = 'Cozinha' AND preco < 300
ORDER BY preco
LIMIT 5;

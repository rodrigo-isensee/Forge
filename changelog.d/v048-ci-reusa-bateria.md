### Alterado
- CI: o push na develop reaproveita a bateria do PR também quando a develop andou depois do último envio do PR; o run do PR publica a árvore do merge de teste no nome do job `árvore testada <árvore>` e o push confere que é a do commit; árvore diferente roda a suíte inteira e o check exigido não muda (CI-REUSA-BATERIA, E14.839).

### Alterado
- Testes: a troca de texto que monta uma variante em mais treze módulos (hooks, doutor, atalho, critérios, selo, pré-envio, partes da suíte, CI e catraca) falha quando o trecho não existe, pelo apoio trocar (tests/trocar_texto.py); antes, o str.replace sem efeito deixava a variante igual ao original e o teste podia passar sem provar nada (SIMPLIFICA-MUTANTES, lote 8, v052 E900.802)

### Corrigido
- Quando o `forge-fechar` traz a base e recomeça, a recusa da conferência dos pareceres passa a mostrar a explicação mesmo com byte nulo ou inválido na saída, e só a linha de aviso da suíte é trocada; o arquivo de saída dos comandos não vem mais do ambiente (v052 E900.1583)
- O `forge-fechar` passa a escapar o nome da coluna do quadro antes de imprimir, no ensaio e depois de mover o cartão: caractere de controle no quadro não chega mais ao terminal (v052 E900.1583)

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-destino-conferido
commit: d5b9136b14399f0f942e9ebdfd3e758323363007
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, volta de versão com destino conferido (E900.479, PR 1815)

**Veredito:** reprovado, por um achado bloqueante. **Afrouxamento real: não:** a volta passou a gravar em menos lugares, e nenhuma regra, guarda ou asserção de teste saiu. As specs antigas de mutação mudaram só para acompanhar as linhas movidas e provam as mesmas guardas.

**Correção deste parecer:** a primeira versão, no mesmo head, saiu aprovada e estava errada. As minhas sondas não cobriam o caso do A1; depois de ler o parecer de QA, eu o reproduzi com sonda própria. Vale esta versão.

O item é reservado: o detalhe do A1 está só no relatório da etapa.

Gatilhos: nenhum da lista da R-SEGURANCA; o A1 bloqueia por ser defeito de comportamento provado.

- ci: d5b9136b14399f0f942e9ebdfd3e758323363007 verde

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:87 · a conferência não cobre o caminho final da gravação em todos os casos; reproduzido em repositório de brinquedo, contra a promessa da linha 10. Corrigir com teste e mutante. Detalhe no relatório reservado.
- A2 (recomendado) bin/forge-voltar-versao:143 · não explorável: na recusa com a `develop` aberta em outra worktree, a troca para a base falha sem aviso e a branch criada para a volta fica; rodar de novo para em "já existe". Conferir o retorno e dizer na mensagem que a branch ficou.

## Sondas

## O que foi conferido
- **Destino da cópia:** cada destino é resolvido e comparado com a `.forge/` do projeto (`bin/forge-voltar-versao:86-87`). Isso fecha os casos que o PR testa, mas não todos (A1).
- **Ordem:** a conferência vem antes de trocar o plugin (`bin/forge-voltar-versao:223`) e se repete na branch nova, antes do primeiro arquivo (`bin/forge-voltar-versao:141`). A lista conferida e a copiada saem da mesma função (`bin/forge-voltar-versao:64`).
- **Recusa:** sai 1, não copia nada, lista os caminhos escapados (`bin/forge-voltar-versao:91`) e volta à branch de antes.
- **Uso legítimo:** projeto aberto por um caminho que é atalho e atalho que fica dentro da `.forge/` seguem funcionando.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação de ponta a ponta, a catraca e as três specs de mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente. O caso do A1 não tem teste, por isso o CI não o acusa. Aqui rodou só `tests/test_voltar_versao_destino.py`: 8 testes, verdes. As sondas próprias usaram repositório de brinquedo.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; as varreduras de segredo e de análise estática não estão instaladas aqui. Este parecer cobre o delta do PR, não o comportamento que já existia nem os outros comandos. As observações fora do delta foram ao relatório da etapa.

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-nomes-e-saida
commit: 00c93ef0c8a2cdeeeed2d1c024b037b21299c66b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1084 (PR 2002)

Aprovado, sem achado no que o PR muda. Na `--conferir` e na `--cobertura`, o nome de arquivo não abre mais linha própria, nem na saída nem na recusa.

Gatilhos: controle do Forge (ferramenta de mutação, arquivo protegido pela catraca).

- ci: 00c93ef0c8a2cdeeeed2d1c024b037b21299c66b verde

afrouxamento real: não. Nenhuma recusa saiu e nenhum código de saída ficou menor nas sondas. O PR troca caractere de controle só no texto impresso, depois de decidido o veredito, e passa a recusar a spec de nome fora do UTF-8 na árvore. As duas specs de mutação editadas seguem com as mesmas guardas e os mesmos testes, e só acompanham a linha nova.

## Achados

## Detalhe dos achados
**Nome que forje aprovação na saída que o CI lê: não encontrei.** O job de mutação decide pelo código de saída (`.github/workflows/ci.yml:879`), não pelo texto, e a lista das specs do diff reprova nome fora de letras, dígitos, ponto, hífen e sublinhado antes de a ferramenta rodar. A checagem de abertura do PR também decide pelo código (`bin/forge-abrir-pr:90`).

**Resto 1, a rodada direta escreve o caminho da spec como veio.** Severidade: informativa. Já valia na develop, com saída igual na base e no head. O texto pode confundir quem lê o registro, mas o código de saída não muda, e o filtro de nomes do CI barra o caso.

**Resto 2, o JSON aninhado demais não tem recusa própria.** Severidade: informativa. Já valia na develop, com o mesmo código na base e no head: a `--conferir` e a `--cobertura` recusam com 2, sem o nome da spec, e a rodada direta sai com 1 e a pilha do erro. Nenhum dos modos aprova.

Os dois restos ficam fora do diff e não pedem mudança neste PR. O que mais vi de anterior, também igual na base e no head, vai no relatório.

## O que foi conferido
Diff lido: 15d93b6c4..00c93ef0c, os sete arquivos, e quem lê a saída da ferramenta nos workflows e em `bin/` e `scripts/`.

- Dez caracteres de controle, de quebra de linha ou de inversão de texto no nome, em quatro formas de chamada, na base e no head. Na base, oito deles abriam linha falsa; no head, nenhum. O código foi 1 em todas.
- Spec de nome fora do UTF-8 na árvore: 0 na base e 2 no head, também com a localidade C.
- Nomes legítimos com acento, espaço, ideograma e acento combinante, na localidade C: aceitos, com saída igual à da base.
- A mensagem de recusa com nome fora do UTF-8 sai numa linha, sem erro de escrita.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests/test_mutante_nomes_e_saida.py` (8 testes, verdes) e as sondas acima, em repositórios descartáveis. A suíte e a mutação são as do CI. O `gitleaks` não foi usado: lacuna registrada; na leitura do diff não há segredo.

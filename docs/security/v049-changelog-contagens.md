---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-changelog-contagens
commit: d5d67dd97b11bca48fc8c2eda9dbc45aa5d6e5ab
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 E1.1152 (PR 1358, cartão BRIEF-RELEASE-PRE-REQUISITOS-DA-MARCA, fatia I-257)

Diff lido: `git diff origin/develop...d5d67dd9` (`bin/forge-changelog`, `tests/test_changelog_contagens.py`, spec de mutante, fragmento do changelog).

- ci: só com d5d67dd97b11bca48fc8c2eda9dbc45aa5d6e5ab verde (run 48272390827: bateria, instalação, catraca e as 10 partes da suíte em pass; pendente só a espera do parecer)

## Gatilhos
Gatilhos: arquivo de controle (`bin/forge-changelog`, ferramenta da marca de release).

## Achados
- A1 (recomendado) bin/forge-changelog:245 · não explorável: o número só vai ao terminal, depois da gravação. Linha `- ` na coluna 0 dentro de bloco de código cercado em [Não publicado] conta como entrada (sonda: 2 entradas reais, saída 3); nos fragmentos o leitor já recusa a cerca na coluna 0

## Sondas

## Detalhe dos achados
- **Nada novo lido** (`bin/forge-changelog:245-246`). A contagem usa só `antigas` e `agrupado`, já carregados e conferidos antes (`:221-227`, `conferir_caminho` e `conferir_pasta_de_fragmentos` intactos); não abre arquivo, caminho, variável de ambiente nem argumento novo. Roda depois de gravar o CHANGELOG, os manifestos e apagar os fragmentos, então não muda o que é gravado. Entrada vazia sai antes (`:228`, "Nada a publicar").
- **Leitor automático.** Nenhum consumidor da saída de `release` em `bin/`, `scripts/` ou `.github/`: o `forge-fechar` (`:2087`) roda o `release` sem capturar a saída, e o corpo da marca e o "Como medir" vêm de `corpo_da_marca` e `medir_a_marca`, não desta linha. A frase antiga segue como prefixo intacto (teste `test_frase_antiga_fica_e_o_changelog_gravado_nao_muda`, que confere também o CHANGELOG byte a byte), e o `--anexar` não muda (`:295`, `test_anexar_fica_com_a_saida_de_hoje`). Os pareceres antigos que citam a frase continuam batendo pelo prefixo.
- **Sem afrouxamento.** O diff não toca `tests/config.json`, `docs/regras/` nem `tests/test_changelog.py`; nenhuma checagem foi removida.
- **A1.** Sonda num repositório de brinquedo: `[Não publicado]` com `- antiga` e um bloco cercado contendo `- dentro do bloco`, mais um fragmento com `- a` e um bloco indentado (continuação): saída `3 entrada(s) na seção`, real 2. Fragmento com cerca na coluna 0 sai com rc=1 (formato inválido), então o desvio fica só nas linhas antigas de `[Não publicado]`, que no Forge chegam vazias (os PRs usam fragmentos). Severidade: informativa. Correção mínima: ignorar as linhas entre cercas ao contar `antigas`, ou documentar que a contagem é de linhas `- ` na coluna 0. Esforço: P. Dono: o autor da E1.1148.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sonda local em brinquedo (biblioteca padrão), os 5 testes novos um por vez (OK), as duas trocas de `tests/mutantes/v049-changelog-contagens.json` (contar fragmentos em vez de linhas; zerar as linhas antigas de `[Não publicado]`) aplicadas à mão numa cópia (`git archive`), cada uma derrubada pelo teste da spec (o `forge-mutante` recusou rodar pela carga da máquina). Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).

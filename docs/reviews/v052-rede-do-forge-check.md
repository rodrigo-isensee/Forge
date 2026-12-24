---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: 9ec3012202f1bac08e017c5f3ea83c501211e186
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, rede do git do forge-check pela configuração do usuário (E900.61, PR 1743)

## Achados

- A1 (bloqueante) tests/test_brief_forma_aceita.py:159 · o teste copia o `forge-check` sem o `forge_pareceres.py`, que o `ls-remote` do `git()` agora carrega: sai com rc 2 antes da linha `escrita:` (passa na base, falha no head). Correção: incluir `forge_pareceres.py` na lista de arquivos copiados.
- A2 (recomendado) bin/forge-testes:236 · com a correção do A1, o `test_brief_forma_aceita` passa a copiar o `forge_pareceres.py`: acrescentar o teste à linha do módulo no mapa, como os outros que o copiam.
- A3 (recomendado) bin/forge-check:689 · a docstring do `git()` não diz que o `ls-remote` e o `fetch` dependem do `forge_pareceres.py` ao lado do script e que, sem ele, o processo sai com rc 2, e não com o código 128 da config ilegível.
- A4 (recomendado) bin/forge_pareceres.py:40 · o `rede_do_usuario` corta `OPCOES_DE_REDE` pela posição (`0` ou `1:`) e supõe o `--upload-pack` em primeiro. O comentário da constante não diz isso; escrever que a ordem importa.

## Sondas

- S1 · `python3 -m unittest tests.test_brief_forma_aceita.EscritaDoDestino.test_caso_7_politica_ilegivel_reprova_nao_conferida` no head · espera: OK, como no Base-sha · obtido: FAIL, `bin/forge_pareceres.py ausente ao lado do forge-check; nada feito`

## Parecer
Reprovado por um bloqueante, de correção em uma linha de teste. O código da rede está certo no que foi lido e testado.

afrouxamento real: não. Nenhuma guarda sai e nenhum teste perde caso: o `ls-remote` e o `fetch` passam a aceitar menos da config da cópia e menos protocolos do que antes. A linha mudada no mapa de `bin/forge-testes` só acrescenta um teste.

**A suíte vermelha (parte 4/10) é o PR, o teste ou a máquina?** É o PR. O mesmo teste passa no Base-sha e falha no head, aqui e no CI. O teste monta um plugin mínimo, com `forge-check` e `forge_erros.py`; o `git()` passou a carregar também o `forge_pareceres.py` nos comandos de rede, e a montagem não acompanhou. Com o arquivo na lista, `tests.test_brief_forma_aceita` e `tests.test_conferente_estavel` passam (25 testes). As outras nove partes da suíte ficaram verdes neste commit.

**Pode aparecer fora do teste?** Só com o `forge-check` separado dos módulos de `bin/`, forma que o plugin não entrega e em que o `brief` já não funcionava. Nesse caso a saída é fechada: rc 2, com a mensagem, sem resultado aprovado.

**A função está no lugar certo e é a única via de rede do `git()`?** Sim. Ela fica ao lado do `git_lido`, com quem divide `OPCOES_DE_REDE`, e o `git()` a chama num ponto só, para os dois comandos de `GIT_REDE`; fora deles segue sem transporte. O `rede` do `forge_git.py` não serviria: só aceita URL https vinda de fonte protegida, e aqui o `origin` é o da cópia.

**O código que lê e devolve as chaves do usuário está claro?** Sim, com a ressalva do A4. A separação por escopo, o valor padrão por chave e a ordem do ajudante de credencial (o vazio e depois os do usuário) estão explicados na docstring e conferidos por teste.

**A spec a mais cabe na entrega?** Sim. São 22 mutantes, todos de linhas deste diff, em três arquivos por causa do teto de 8 por arquivo.

**Mutantes, conferidos por leitura; nenhum rodou aqui.** Os três jobs de mutação do CI ficaram verdes neste commit. Cada guarda da tabela tem mutante, e o teste apontado cai pela guarda:
- a condição que liga a rede do usuário: a chave da cópia volta a valer; a leitura única da config ilegível vira duas; e, fora da rede, o comando nem termina (cai por erro da função, antes da contagem de processos);
- a leitura da config que falha, também por sinal: o comando rodaria;
- o aviso: sai sem falha, sai sem chave trocada, falta no erro ou falta no tempo esgotado;
- o escopo da worktree, o ajudante de credencial (tirar o da cópia e repor o do usuário), o ssh, o programa de senha, o apelido e o `uploadpack`;
- as opções do `fetch`, os protocolos aceitos, a busca do clone parcial, o nome fora do UTF-8, a conta escondida no aviso e a mensagem de tempo esgotado.

**Testes do diff:** `tests.test_git_neutro.RedeDoUsuario` e `tests.test_forge_pareceres`, 250 testes, OK.

**Tamanho:** 51 linhas de código e um comportamento só. O PR traz medida, critério de reversão e o que não foi verificado.

CI do commit revisado: parte 4/10 da suíte em falha (A1); as demais partes e a mutação, verdes.

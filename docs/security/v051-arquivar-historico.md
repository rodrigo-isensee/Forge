---
tipo: revisao-seguranca
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: eafbbf2c0ed44a0612d29bba0639ab398f8788ac
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v051 (E2.9, PR 1405, `forge-check arquivar-historico`), revalidação

Revalidação no head eafbbf2c, pelo delta 837237bd..eafbbf2c (`forge-check parecer delta`; no domínio só bin/forge-check, relido inteiro no `cmd_arquivar_historico`). O código fecha A1 e A2 e nenhum ataque da rodada anterior reabre. Segue reprovado só pelo CI do head: a parte 5/10 da suíte falha, desta vez por um teste que ficou errado depois que o PR 1404 entrou na develop (A3).

Gatilhos: controle protegido (bin/forge-check), registro do pedido (linhas protegidas pelo hook conformidade), escrita em arquivo.

CI do head eafbbf2c0ed44a0612d29bba0639ab398f8788ac: vermelho em `suíte (python 3.12, parte 5/10)` e `bateria` (run 48820990165); sem linha de CI verde neste parecer.

## Achados
- A3 (bloqueante) bin/forge-check:9520 · CI do head vermelho, parte 5/10 (o mesmo A3, causa nova). Com o PR 1404 na develop, o forge_erros já lê o arquivo, e a cópia simulada em tests/test_arquivar_historico.py:100 conta o erro 09:10 duas vezes. Corrigir: tirar a simulação e atualizar com a develop.

## Sondas
- S1 · `python3 -m unittest tests.test_arquivar_historico` no eafbbf2c com bin/forge_erros.py da origin/develop e6738ce2 · espera: OK · obtido: FAILED (failures=1), chave exemplo@2026-01-01 09:10#4f9991c2 duas vezes em depois

## Detalhe dos achados
Achados anteriores:
- A1 (recomendado, não explorável): resolvido. bin/forge-check:9546 marca como cobertas todas as linhas do trecho que o `finditer` do `LINHA_PROTEGIDA` casa no texto inteiro, e nenhuma delas sai. Teste: `test_protegidas_pelo_hook_seguem_no_pedido` com `DATA_VAZIA`. O mutante M21 morre.
- A2 (recomendado): resolvido. Se gravar ou fazer o fsync falha (bin/forge-check:9568-9575), o comando sai com rc 2 e o pedido fica igual byte a byte. Teste: `test_falha_ao_gravar_o_arquivo_deixa_o_pedido_igual`. Apliquei à mão, numa cópia, MO (pedido reescrito antes do arquivo), M22 e M23 (MF, sem fsync): os três morrem.
- A3 (bloqueante): continua. É o mesmo portão do CI vermelho, com o mesmo id e arquivo da rodada anterior; a âncora fica no comando cujo teste falha e a correção vai no teste. O SaidaSanitizada da rodada anterior passa (`caminho_impresso` em 9559-9560, e `nome` nas mensagens seguintes). A falha agora vem do teste da integração com o E2.1. Severidade: nenhuma como ataque. Esforço P. Dono: tech-lead.

Regra nova, a linha que cita etapa ainda em `## Etapas` fica no pedido (bin/forge-check:9547 e 9551). Ela só tira linhas do conjunto que sai e nunca põe nenhuma, então o conjunto movido é um subconjunto do que a rodada anterior aprovou. Não dá para usá-la para tirar do pedido uma linha protegida.
- Linha forjada que cita uma etapa listada (`E1.1 entregue`, forjada) fica no pedido, como ficaria sem o comando. Quem a forja já tinha escrita no pedido, e o arquivamento não lhe dá nada a mais. Linha forjada que cita etapa inexistente sai sozinha (sonda local).
- Esconder o estado de uma etapa: a tokenização `[\w.]+` é a mesma do `etapas_do_proximo` (9380). O id fora de `[\w.]` (`E1.1.` e `E1.1.2`) também não casa no `ID_DE_ETAPA_ARQUIVADA` (9418), então toda linha que dá estado a uma etapa listada fica. `test_estado_das_etapas_listadas_nao_muda` prova o mesmo estado antes e depois, e o M20 morre.
- Informativo, sem achado. Uma linha comum entre uma linha em branco e uma `DECISÃO DO DONO` sem marca sai, e o hook passa a casar a decisão junto com a linha em branco (a chave muda de `DECISÃO…` para `\nDECISÃO…`). O texto da decisão fica, e o `ler_pedido_brief` lê a decisão por linha (`strip`), sem mudança. Só o hook compara o multiconjunto, dentro de cada edição, e o efeito pior é barrar uma edição futura que apague essa linha em branco (falha fechada).

Ataques da rodada anterior, refeitos no eafbbf2c com as mesmas sondas: selo, entrega, parecer e DECISÃO na mesma linha (0 perdidas), linha de data vazia, `docs/pedidos/arquivo/` como link, link plantado no `-1` (vai para o `-2`), pedido como link, `--ate` com quebra, caminho `../x` e `/etc/passwd`, teto (1123329 bytes, rc 2, pedido igual). Todos seguem fechados. O `TETO` de bin/forge_erros.py:20 segue 1_000_000 (decisão do dono de 2026-12-11 12:30), e o delta não toca hooks/ nem bin/forge_erros.py. O pedido segue regravado no mesmo inode, sob o `flock`.

Mutantes: o `forge-mutante` recusou por carga (load1/nproc 1.00, teto 0.75, nada executado). Apliquei M20 a M23 (tests/mutantes/v051-4.json) e o MO à mão, numa cópia: todos morrem. `tests.test_arquivar_historico` no head: 16 testes OK sem a develop e 1 falha com o forge_erros da develop (S1).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com sondas locais e mutantes aplicados à mão. Não rodei varredura de segredos nem de dependências: o delta não traz dependência nem credencial.

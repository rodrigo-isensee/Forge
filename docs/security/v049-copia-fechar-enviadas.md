---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: ebc7d3499fe9fb3a9d06514ebd1c85b655211eb2
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, PR 1513 (C10b, o fechar soma varrer --apagar e --apagar --enviadas; E1.2347)

Escopo da etapa: teto de tempo, variável de ambiente hostil, vigente sem o modo, falha que mude o código de saída, rede com origin privado. Lido: o diff `23943406..ebc7d349` em `scripts/jarvis`, `scripts/jarvis-forge`, `README.md` e os testes novos; a tabela de ataques do C10b em `docs/arquitetura/copia-leve-disco.md:285-290`; o `do_origin` de `bin/forge-copia:501-512` (fora do delta, só para a dimensão de rede).

## Achados
- A1 (bloqueante) scripts/jarvis:133 · FORGE_LIMPEZA_TETO com zero à esquerda e dígito 8 ou 9 (080, 099) passa a validação de :32 e quebra a conta de base 8 do resto do teto: o fechar aborta, o claude reabre depois de fechado e a sessão sai 1, não com o código do claude (S1)
- A2 (recomendado) scripts/jarvis-forge:132 · mesma conta com FORGE_LIMPEZA_TETO=080: o --enviadas e a linha de aviso somem em silêncio (o código do claude fica); e 010 vira teto de 8 s no --enviadas dos dois atalhos. Mesma correção do A1

## Sondas
- S1 · FORGE_LIMPEZA_TETO=080 jarvis --sem-tmux proj (harness de tests/test_jarvis_limpa_wt.py, claude falso sai 7) · espera: rc 7, 1 sessão, 1 limpeza · obtido: rc 1, 2 sessões do claude, 2 limpezas (com 300: rc 7, 1 sessão)

## Gatilhos
Gatilhos: execução fora do sandbox no atalho de todos os projetos, remoção de pasta, git e gh com a credencial do dono ao fechar, afrouxamento (D3 = 4b, LIMPEZA-AO-FIM-DO-ITEM).

## Detalhe dos achados
**A1** · evidência: `scripts/jarvis:32` aceita `^[0-9]{1,3}$` entre 1 e 300 (o `[ -lt ]` lê em decimal), e `scripts/jarvis:133` faz `$((teto_limpeza - ...))`, que lê `080` em base 8 e dá erro de expansão. O erro aborta o comando de topo inteiro (o `if` de `:160` ou o laço de `:169`), não só a função: o `fechar` não chega ao `exit`, o script segue para o laço supervisor e abre o claude de novo. Na base (`23943406`) o teto só ia ao `timeout`, que lê decimal: regressão deste PR. · caminho: valor com zero à esquerda no ambiente do dono (digitado, num dotfile, ou repassado pelo tmux em `:59`); quem ganha não é um atacante externo, mas a falha cai numa dimensão que a etapa pede (ambiente hostil, código de saída) e reabre sozinha uma sessão em `--permission-mode auto` que o dono fechou. · severidade: média. · correção mínima: depois da validação, nos dois atalhos, normalizar `teto_limpeza=$((10#$teto_limpeza))` (ou exigir `^[1-9][0-9]{0,2}$` e recusar com rc 2), e um teste por atalho com `080` (rc do claude, 1 sessão, as 2 chamadas) e com `010` (teto 10 no `timeout`, pelo `TIMEOUT_FALSO`). · esforço: P. · dono: `tech-lead` (autor do C10b).

**A2** · evidência: `scripts/jarvis-forge:55` e `:132`; sonda no harness de `tests/test_jarvis_forge_limpeza.py` com `STUB_CLAUDE_RC=7`, `STUB_COPIA_RC_ENVIADAS=2`, `FORGE_LIMPEZA_TETO=080`: rc 7, 1 sessão, só a chamada `varrer --apagar` e nenhuma linha de aviso (com `300`: as 2 chamadas e o aviso "saiu com 2"). Aqui o `limpar_ao_fechar || true` está no topo, e o `exit "$rc"` de `:387` segue com o código do claude. · caminho: o mesmo do A1; falha fechada (nada apaga a mais), mas quebra o contrato "uma linha de aviso se falhou". Com `010` a `060`, o resto vira octal e encurta o teto do `--enviadas` (nunca o alonga). · severidade: baixa. · correção: a do A1. · esforço: P. · dono: `tech-lead`.

**Conferido sem achado**
- Teto: os dois passos somam no máximo o teto mais a fração de segundo do `SECONDS`; o `--apagar` cortado (124) encerra; resto 0 não chama `timeout 0` (`scripts/jarvis:132-134`, `scripts/jarvis-forge:131-133`); `SECONDS` hostil no ambiente não injeta nem desloca a diferença (sonda local com `abc`, `a[$(...)]`, `99999999`, `-5`: diferença 1 s nos quatro). Testes: `test_o_enviadas_recebe_o_que_sobrou_do_teto`, `test_sem_sobra_do_teto_o_enviadas_nao_roda`, `test_apagar_cortado_pelo_teto_nao_roda_o_enviadas`, `test_enviadas_pendurado_e_cortado_pelo_teto`.
- Vigente sem o modo (`scripts/jarvis-forge:144-147`): sem a marca, só `varrer --apagar` e uma linha de aviso; falso positivo da marca leva a erro de argumento da ferramenta, que avisa e não apaga. No `scripts/jarvis`, a ferramenta vem do mesmo `installPath` do trampolim (`scripts/instalar-atalho.sh:14-32`), então não há mistura de versões.
- Código de saída, fora o A1: `|| rc=$?` em cada passo e `limpar_ao_fechar || true`; `test_enviadas_que_falha_avisa_e_nao_vira_o_rc_da_sessao` nos dois atalhos.
- Rede com origin privado: o `ls-remote` e o `gh` são os do C10 (`bin/forge-copia:504-512`, `GIT_TERMINAL_PROMPT=0`, `BLINDADO`); sem credencial, saem diferente de 0 e o `--enviadas` aborta sem apagar, e o fim do item já rodou antes (tabela `docs/arquitetura/copia-leve-disco.md:287`). Com a credencial do dono, só sai cópia com tudo num ramo vivo do `ls-remote` de agora; a decisão da credencial segue no C4.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git, gh (leitura), o harness dos dois testes do PR para as sondas. `gitleaks`, `shellcheck` e `zizmor` não foram usados (o diff não traz segredo nem workflow; o shellcheck roda no CI).

## Parecer
Reprovado pelo A1 (bloqueante); o A2 sai com a mesma correção.
- ci: ebc7d3499fe9fb3a9d06514ebd1c85b655211eb2 verde

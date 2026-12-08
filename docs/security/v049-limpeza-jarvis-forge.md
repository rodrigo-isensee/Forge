---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: ecd325480e2736396b7d9ea7ef80f44600351d17
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1329, LIMPEZA-CLONES-VELHOS, PR-9), volta 1

Etapa E1.1012. Revalidação por delta: `forge-check parecer delta` de 119ed2be..ecd32548; no domínio só `scripts/jarvis-forge` (2 trechos); fora do domínio o teste do módulo e as specs de mutante, lidos só para conferir a prova do A1. A rodada anterior fica no git (parecer reprovado no head 119ed2be).

Gatilhos: remoção de pasta fora do sandbox, execução de ferramenta da fábrica fora do sandbox ao fechar a sessão.

## Resumo
A1 corrigido: `scripts/jarvis-forge:127` chama `timeout "$teto_limpeza" python3 -I "$ferramenta" varrer --apagar`. Prova de comportamento, não de texto: o `forge-copia` falso grava `sys.flags.isolated` e o teste `test_a_ferramenta_roda_isolada_mesmo_com_pythonpath` põe um `sitecustomize.py` que sai 99 no `PYTHONPATH`; a chamada registrada é `isolado=1` e o rc é 0. O mutante que tira o `-I` está em `tests/mutantes/v049-limpeza-jarvis-forge-2.json`, e o do teto passou a mirar a linha nova (`tests/mutantes/v049-limpeza-jarvis-forge.json`). Compatível: `python3 -I bin/forge-copia --help` sai 0.

Repasse na reentrada do tmux (`scripts/jarvis-forge:353`): `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO` vão no `env` do comando da sessão, com os valores já validados nas linhas 49 a 56 (só `0|1` e inteiro de 1 a 300; fora disso rc 2 antes de abrir) e citados por `printf '%q'`; não há injeção no comando do tmux. Antes, com um servidor tmux no ar, o opt-out `FORGE_LIMPEZA=0` do dono se perdia e a sessão limpava mesmo assim; o tmux falso agora roda com `env -i` como o real e o teste `test_dentro_do_tmux_o_opt_out_e_o_teto_chegam_a_sessao` prova os dois repasses.

Troca de nome das specs de mutante (`v049-limpeza-9*.json` para `v049-limpeza-jarvis-forge*.json`), fora do brief declarado: conferida no delta; os mutantes da spec antiga seguem com as mesmas guardas e testes, só o campo `pedido` mudou e entraram guardas novas; nenhuma afrouxada.

Achados anteriores: A1 (bloqueante) corrigido. O cartão fora do delta (`bin/forge-copia:599`, `terminar_lixo`) segue aberto como cartão G1.2, sem bloquear este PR.

CI: no head ecd32548 todos os checks da bateria, da suíte (10 partes), da instalação e da catraca estão `pass`; só `bateria (espera parecer)` está pendente, e ele espera justamente os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta; `tests/test_jarvis_forge_limpeza.py` rodado sozinho com `FORGE_SUITE_PROCS=1` (13 testes, OK). A suíte inteira fica no CI.

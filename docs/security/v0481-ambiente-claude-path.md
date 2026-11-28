---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v0481-ambiente-claude-path
commit: 310fdb29b6f82d875c5a04d10384716fd6350c2c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v0481-ambiente-claude-path (PR #965, voltas 2 e 3, E14.20)

Revalidação por delta no head 310fdb29. As rodadas anteriores (df4b2bf9, E13.9; 75f2e456, E13.24) ficam no git; aqui vão só o delta lido e o estado dos achados.

## Gatilhos
Gatilhos: script de preparo da estação executado como root (scripts/preparar-estacao.sh), configuração do container com código baixado e executado no início (postStartCommand do .devcontainer).

## Detalhe dos achados
**Delta lido** (`forge-check parecer delta`, 75f2e456..310fdb29): `delta: nenhum arquivo do domínio mudou`. Fora do domínio, só `tests/mutantes/v0480-ambiente-recriacao.json` (o `de` de M7, M12 e M16 alinhado à linha nova da regex, em scripts/preparar-estacao.sh:198 e :194), `tests/test_reval_delta.py:147` (a contagem do README.md em test_guia_varios_projetos.py vai de 1 para 2, que é o número real de linhas: `grep -c README.md` dá 2) e os pareceres das outras rodadas. Nenhum desses arquivos é controle do Forge nem afrouxa uma guarda: o `para` de cada mutante e os testes ligados a ele não mudam, só o texto de origem que o mutante procura; a lista do reval só registra uma citação a mais, com o mesmo motivo `teste-le`.

**Achados anteriores:** A1 da 1ª rodada (SC2016) resolvido desde o 75f2e456; nenhum achado aberto.

**Verificação no 310fdb29:**
- `bin/forge-mutante --processos 1 tests/mutantes/v0480-ambiente-recriacao.json`: rc=0; M7 e M12 `morreu` (preparar-estacao.sh:198), M16 `morreu` (:194).
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece`: 6 testes, OK.
- CI (run 46170588506, pull_request, headSha 310fdb29): suíte partes 1/5 a 5/5, bateria (verificações longas), bateria (passos), bateria (python 3.14), instalação, teto de pulados, árvore já provada e catraca verdes; vermelhos só `bateria (pareceres)` e `bateria`, que esperam os pareceres deste head.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: shellcheck (presente). Lacunas: gitleaks, zizmor e actionlint ausentes no PATH (não instalados, R-CUSTO). Nenhum workflow nem script mudou no delta.

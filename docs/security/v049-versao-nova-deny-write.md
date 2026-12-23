---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-nova-deny-write
commit: cf3f1f00553b7751d8551fe76b25a023bdfbe604
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1631 (VERSAO-NOVA-FORJADA-DERRUBA-VD3, PR-0a)

Etapa E1.3190. Base `develop` e21105d01, head cf3f1f005 (4 commits). Lido: `bin/forge-init:245-246`, `hooks/doutor.py:338-345`, `docs/engineering/v049-trecho-deny-write.patch`, `bin/forge-testes:316`, `docs/hooks.md:159`, `tests/test_sandbox_controle.py`; leitores do cache em `hooks/doutor.py:72-76` e `bin/forge-check:13522-13550`. Referência: D1 do desenho `docs/kanban/desenho-versao-patch-2112.md` §1 e V1.2a da lista `v049-versao-patch-v2` (commit eaceb5f8).

## Gatilhos
Gatilhos: controle de escrita do sandbox (denyWrite), hook de início de sessão, guarda de versão VD-3.

## Detalhe dos achados
Sem achado no delta. O PR só aperta:
- V1.2a (D1, item 1): o patch acrescenta `.forge/run/versao-nova` e `.forge/run/abertura` ao `denyWrite` do modelo, sem tirar entrada (`test_o_patch_so_acrescenta_dois_caminhos_ao_denywrite`, `test_modelo_com_o_patch_nega_a_prova_da_guarda_de_versao`). As sondas S2 e S4 (`echo >`, `open('.for'+'ge…')`, `os.path.join`, `rm` e recria, `mv` por cima) dão rc ≠ 0 no bubblewrap e o doutor, fora do sandbox, troca o arquivo e o comando seguinte lê o novo (`tests/test_sandbox_controle.py:413-451`). No PC o bubblewrap não monta (namespace negado) e os dois testes pulam; no CI do head eles rodam, porque ali pular reprova e o `teto de pulados` está verde.
- D1, item 2: os placeholders `{}` e `null` (`hooks/doutor.py:343`, `bin/forge-init:245-246`) se comportam como o arquivo ausente. `ler_cache_versao` devolve `{}`, e `comparar_com_o_cache_do_projeto` só bloqueia com `defasado is True` (`bin/forge-check:13540`). Os dois só criam o que falta: `lexists` e `-e || -L` não seguem nem regravam link nem prova existente (`test_forge_init_nao_regrava_a_prova_da_guarda_de_versao_que_existe` e o teste do início de sessão). `abertura` ainda não tem leitor neste head.
- N6 continua valendo, porque `.forge/run/` não vai ao git (`test_o_denywrite_do_forge_nao_cobre_arquivo_versionado`).

Resíduo declarado (não é defeito do PR): o template não muda neste PR. O trecho vai como patch ao dono, e até ele aplicá-lo (e até o PR-0b migrar os projetos que já existem) o S2 continua explorável. O CHANGELOG diz isso.

Plano em cartões (fora do delta, G1.2):
- Cartão novo, VD3-SEM-MARCA-DO-PROJETO (média, dono `forge:tech-lead`, esforço P/M). A guarda VD-3 também cai sem forjar o cache. `bin/forge-check:13527` acha o projeto pelo `.forge/versao`, que é versionado e por isso fica fora do `denyWrite` (N6). Quem renomeia o marcador recebe `ok`. Reproduzido na cópia, com `comparar_com_o_cache_do_projeto` sobre a pasta de sonda: com o marcador, `('atrasada', '0.1.0')`; sem ele, `('ok', '')`. Caminho de ataque: um agente no sandbox do projeto roda `mv .forge/versao x`, depois o `forge-check pr`, e desfaz. A prova de atraso fica intacta e é ignorada. Correção mínima: na raiz do repositório (`raiz_principal`), um `.forge/run/versao-nova` sem `.forge/versao` vira `versão não conferida` em vez de `ok`, com teste. É a mesma família de V1.2g e do limite da pasta mãe (`docs/hooks.md:159`). O texto da D1, "a guarda fecha com o denyWrite", só vale com esse cartão.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: bubblewrap presente mas sem namespace no PC (a prova por execução é a do CI do head, run 50840878536, suíte 10/10 e `teto de pulados` verdes); gitleaks e zizmor ausentes do PATH, o que é lacuna. O diff não toca workflow e não traz credencial.

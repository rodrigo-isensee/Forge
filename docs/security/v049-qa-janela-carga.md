---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-qa-janela-carga
commit: 7abcb5fb0cc667b52d33c4f0054fc065d0a8ae49
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049-qa-janela-carga (PR 1324, E1.990)

Delta lido (`origin/develop...7abcb5fb`, 4 arquivos): `skills/qa-testing/SKILL.md:45-47` (item novo na seção `## E2E`), `bin/forge-testes:280-282` (tupla do MAPA), `tests/test_qa_janela_carga.py` (12 casos) e o fragmento `changelog.d/v049-qa-janela-carga.md`.

## Gatilhos
Gatilhos: arquivo de controle (`bin/forge-testes`, MAPA de seleção de testes)

## Achados

## Sondas

## Detalhe dos achados
- **MAPA (`bin/forge-testes:280-282`):** a tupla de `skills/qa-testing/SKILL.md` mantém `test_comando_pronto` e `test_qa_mock_contrato` e só soma `test_qa_janela_carga`; a seleção por delta fica maior, nunca menor. Nenhum teste sai da seleção, nenhuma guarda afrouxa. Sem caminho de ataque.
- **Texto da skill (`skills/qa-testing/SKILL.md:45-47`):** endurece o portão (sem a janela de carga, o parecer sai inconclusivo, nunca aprovado; falha fechada). Não promete ferramenta do Forge: `cpu.pressure` é arquivo do kernel (cgroup v2, PSI), não comando; o teste barra `forge-check` e `forge ritmo` no item (`tests/test_qa_janela_carga.py:52`). O item anterior ("Teste que não rodou não aprova") segue intacto (`test_item_anterior_segue`).
- **Neutralidade e tetos:** o item não cita projeto, linguagem nem stack; linhas até 100 colunas (`test_linhas_ate_100_colunas`). Neutralidade e métricas de skill verdes no CI do head.
- **Teste novo:** só lê a skill do repositório, sem rede, subprocesso nem escrita; rodado localmente (`FORGE_SUITE_PROCS=1`): 12 testes, OK.
- **Ordem de merge:** o brief manda o PR entrar só depois da 0.49.3 na main; a main está em 0.49.2 e o PR está em rascunho. Condição do merge, não do parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head 7abcb5fb: 21 checks verdes, 5 pulados por condição de evento, 1 pendente (`bateria (espera parecer)`, que aguarda este parecer). Varreduras de segredo e de dependências não se aplicam ao delta (texto e teste sem dependência nova).

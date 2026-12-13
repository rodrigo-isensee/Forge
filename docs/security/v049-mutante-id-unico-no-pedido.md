---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-id-unico-no-pedido
commit: ea12303c335960338a538b73d445f8c7c2bb46de
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1421, MUTANTE-ID-UNICO, E1.1714)

Diff contra a develop (`9b6240be...ea12303c`): só `tests/test_mutantes_id_unico.py` (novo), `tests/test_forge_mutante.py` (import e classe `SpecsDoForge`, `:22` e `:2875-2883`) e o fragmento `changelog.d/v049-mutante-id-unico-no-pedido.md`. O `ea12303c` é merge da develop sem conflito; nenhum código de produção, workflow ou hook tocado.

## Gatilhos
Gatilhos: controle do Forge (teste estrutural novo que reprova spec de mutante; R-CONFORMIDADE).

- ci: ea12303c335960338a538b73d445f8c7c2bb46de verde
- Check-runs do próprio `ea12303c` (run 49060437390): suíte 1/10 a 10/10, baterias (pareceres, passos, 3.14, verificações longas, suíte verde), instalação, teto de pulados, árvore já provada, `catraca` e `catraca (conferência)` em success; só `bateria (espera parecer)` pendente, a espera deste parecer. Rodei aqui `tests.test_mutantes_id_unico` e `tests.test_forge_mutante.SpecsDoForge` (5 testes, OK), sem suíte local.

## Conferência
- Falha fechada: spec ilegível, sem `pedido`, `pedido` vazio ou não texto, raiz lista ou `id` não hashable viram `ValueError` com o nome do arquivo (`tests/test_mutantes_id_unico.py:66-73`), um caso por forma em `test_spec_ilegivel_ou_sem_pedido_reprova_com_o_nome_do_arquivo`. A varredura real tem piso (`tests/test_forge_mutante.py:2881`, mais de 1000 specs), então pasta movida ou vazia não passa calada.
- Sem vazamento: a mensagem cita pedido, id e nome de arquivo, nunca o `de`/`para` da spec (`:82-83`), provado por `assertNotIn("segredo_da_spec", ...)`.
- Regra copiada da ferramenta (`:17-22`) igual a `bin/forge-mutante:510-517`; a ferramenta aplica `basename` e o teste passa `arq.name`, o que dá o mesmo resultado. A pasta `tests/mutantes/` é plana (1721 arquivos, nenhum subdiretório), então o `glob("*.json")` vê o mesmo conjunto que a ferramenta.
- `LEGADO`: 277 pares pedido/id, que confere com o brief; id do legado que deixa de repetir reprova (só encolhe, `:84-86`). Para crescer, o `LEGADO` precisa de edição visível no diff do PR, sob code review; não há segredo, rede nem execução de entrada.
- O import em `test_forge_mutante.py:22` traz só `LEGADO`, `problemas` e `repetidos`, sem a classe de teste: nada roda duas vezes e o módulo importado não tem efeito colateral.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Nota de manutenção, sem caminho de ataque: a cópia de `SUFIXO_DE_SPEC`/`pedido_da_spec` pode divergir da ferramenta se ela mudar; o efeito é falso vermelho ou falso verde no teste estrutural, não brecha (quem muda a regra da ferramenta passa pelo review do mesmo arquivo).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e os testes do item; gitleaks, semgrep e zizmor não se aplicam (sem segredo, código de produção nem workflow no diff).

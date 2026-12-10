---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-readme-sandbox-sed
commit: 37d8e7d485a718419ec023cb59344e92d095dd74
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.936, PR 1314, cartão I1 SED-AVISO-SANDBOX)

Diff de `436483d2` a `37d8e7d4`: 2 commits, 6 arquivos (README.md, bin/forge-testes, changelog.d, 3 testes). Código: 1 linha no mapa; o resto é documentação e teste (H1 bem abaixo do teto). Sem guarda nova, sem mutante declarado, como o brief diz.

## O que foi conferido
- README.md:71, item **Editar arquivo** na seção Sandbox do Bash: diz que o aviso "preserving permissions ... Invalid argument" do `sed -i` não é falha e manda usar a ferramenta Edit (ou Write). Não ensina contornar o sandbox: não cita `dangerouslyDisableSandbox`, exclusão nem caminho fora da lista; só troca de ferramenta (ADR 0009, `R-CONFORMIDADE`).
- bin/forge-testes:286: a regra `README\.md` só ganha `test_readme_sandbox_sed`; `test_forge`, `test_doutor` e `test_guia_varios_projetos` seguem. Nenhum módulo sai do mapa.
- tests/test_reval_delta.py:157: a citação nova `(tests/test_readme_sandbox_sed.py, README.md): (1, "teste-le")` tem motivo certo: o teste lê o README com `read_text` (o `LE_CONTEUDO` exige `teste-le` nesse caso) e a contagem 1 bate com o arquivo (`grep -c README.md` = 1). Chave por arquivo exato; não abre brecha para outro arquivo.
- tests/test_conferir_reversao.py:62: o repositório falso ganha o módulo que o mapa passou a pedir; sem ele o plano dirigido cairia na suíte inteira (acoplamento declarado no comentário da linha 20).
- tests/test_readme_sandbox_sed.py: testa o item real e os ramos de falha do leitor com textos sintéticos (espalhado em dois itens, fora da seção, depois da próxima seção, sem título, texto corrido). Sonda: com o README da base, o módulo falha (`FAILED (failures=2, errors=1)`); com o do head, passa.
- Commits em Conventional Commits em português; fragmento `changelog.d/v049-readme-sandbox-sed.md` presente.

## Testes rodados (um por vez, `FORGE_SUITE_PROCS=1`)
- `python3 -m unittest tests.test_readme_sandbox_sed`: 10 testes, OK.
- `python3 -m unittest tests.test_reval_delta`: 10 testes, OK.
- `python3 -m unittest tests.test_conferir_reversao`: 13 testes, OK.
- `python3 -m unittest tests.test_forge_testes`: 21 testes, OK.

## CI
`gh pr checks 1314`, run 47954266011 com `headSha` 37d8e7d4: todos os checks concluídos verdes (suíte 10/10, instalação, verificações longas, catraca); só `bateria (espera parecer)` pendente, que espera este parecer.
- ci: 37d8e7d485a718419ec023cb59344e92d095dd74 verde

## Parecer
Aprovado no head 37d8e7d4. Faz o que o cartão I1 pede, sem mais: o item do README, o teste de texto e os três ajustes de lista que o módulo novo exige. Sem achados.

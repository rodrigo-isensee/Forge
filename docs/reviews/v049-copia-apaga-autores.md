---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-autores
commit: c4d94a052e1f9e44cd839f024e504d89056eb718
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3229, PR 1645, P5a do COPIA-APAGA-AO-ENVIAR, M14)

Diff de 477548e93 a c4d94a052: `bin/forge-copia` (+31 linhas de código), `tests/test_forge_copia_varrer.py` (classe `Autores` e três falsos ajustados à assinatura nova), `tests/mutantes/v049-copia-apaga-autores.json` e `-2.json` (sete mutantes), `changelog.d/v049-copia-apaga-autores.md`.

## Achados
- A1 (recomendado) bin/forge-copia:1050 · o predicado de forma do autor repete o de autores_vigentes (hooks/agentes.py:868) com divergência pequena (bool em `desde` passa lá, não aqui); quando o M10 tocar hooks/agentes.py, extrair um `forma_de_autor` único e deixar só a política (pula ou levanta) em cada lado

## Parecer
Aprovado. Faz o que a E1.3217 pede, nem mais nem menos: só o `varrer --apagar --entregues` passa `autores=True` (`principal(autores=entregues)` e a releitura do A9 em `antes_do_rename`), o varrer do fechar segue igual; a branch de `escrita` de um autor sem lápide e dentro do `prazo_do_registro` entra no conjunto que segura; `autores` que não é lista, registro fora da forma ou `desde` não finito levanta, e o `except` de `branches_vigentes` devolve None (segura toda cópia), a direção segura pedida. `autores` ausente vale vazio, que é o estado antigo legítimo. `desde` inteiro enorme faz o `math.isfinite` levantar `OverflowError`, que cai no mesmo `except` (segura). Autor gravado noutra sessão (`historico_perdido`) também segura: mais conservador que o aviso do hook, dentro do pedido.

Regras "leitura" do `praticas.md` que alcançam o diff: nomes e tamanho das funções bons (`retomaveis` curta, um propósito); duplicação no A1; regras com ID: R-VERIFY e R-FLUXO sem violação nos commits; segurança, no parecer do `security-engineer` (`docs/security/v049-copia-apaga-autores.md`), citado sem refazer.

Tamanho (H1): 31 linhas de código em `bin/forge-copia`, um comportamento. Commits: dois, Conventional Commits em português, código e teste separados; o item E1.3217 do Entregar tem commit.

Testes: a classe `Autores` cobre no prazo sem lápide (fica), com lápide (sai), fora do prazo (sai), sete formas ruins (fica; o caso "id inválido" fora do prazo mata a troca de levantar por pular), autor de outra branch (sai), sem `autores` (sai), a releitura antes do rename (A9) e o varrer sem `--entregues` que não lê `autores`. Ambiente limpo (HOME, XDG_STATE_HOME, sem token nem SANDBOX_RUNTIME) e o subprocesso com `-I`. Rodei `python3 -m unittest tests.test_forge_copia_varrer.Autores`: 8 testes, OK.

Ferramentas citadas: `bin/forge-mutante --processos 1` com `tests/mutantes/v049-copia-apaga-autores.json` e `-2.json` no c4d94a052: os sete mutantes morreram (guardas em bin/forge-copia:1036, 1046, 1051, 1055, 1301 e 1363); `bin/forge-mutante --cobertura --base 477548e93`: as condições das linhas 1036, 1046, 1051 e 1055 cobertas pelas duas specs. Suíte, mutação das specs do diff, instalação e verificações longas: run CI 50892416908 no c4d94a052, todos success.

- ci: c4d94a052e1f9e44cd839f024e504d89056eb718 verde
run 50892416908 (CI) concluído em success, jobs fora bateria (pareceres), bateria e catraca todos verdes.

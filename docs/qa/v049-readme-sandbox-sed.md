---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-readme-sandbox-sed
commit: 37d8e7d485a718419ec023cb59344e92d095dd74
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (README, Sandbox do Bash, aviso do sed -i; PR 1314)

- ci: 37d8e7d485a718419ec023cb59344e92d095dd74 verde

Escopo: diff do head contra a base (README.md, mapa em bin/forge-testes, CITACOES_CONHECIDAS em tests/test_reval_delta.py, repositório falso de tests/test_conferir_reversao.py, teste novo e fragmento de changelog). Sem guarda nova nem mutante declarado.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| SED-AVISO-SANDBOX: item na seção diz que o aviso não é falha e manda usar Edit ou Write | tests.test_readme_sandbox_sed ItemDoAviso (4 testes) | item único; fora da seção não vale | passou; 3 provam vermelho na base |
| Leitor do teste rejeita texto espalhado, fora da seção, sem título, corrido | RegraDoCorte (6 testes, textos sintéticos) | limites da seção | passou |
| Mapa do README.md leva ao módulo novo sem tirar os de ninguém | bin/forge-testes (diff de 1 linha: só soma o módulo) | n/a | conferido no diff |
| Citação nova do README em CITACOES_CONHECIDAS | tests.test_reval_delta | motivo teste-le, contagem 1 | passou |
| Repositório falso com o módulo novo | tests.test_conferir_reversao | plano dirigido | passou |

## Cenários e resultado real
- Texto: o item só diz que o aviso do sed -i não é falha e manda usar Edit ou Write; não ensina contornar o sandbox.
- Citação: o teste lê o README com Path.read_text, o que casa com o motivo teste-le; a contagem 1 confere (uma ocorrência do nome); não abre brecha.
- Mapa: a regra do README.md mantém test_forge, test_doutor e test_guia_varios_projetos e soma test_readme_sandbox_sed.
- Rodados um por vez, FORGE_SUITE_PROCS=1: test_readme_sandbox_sed 10 OK; test_reval_delta 10 OK; test_conferir_reversao 13 OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 436483d2f3c8f34708bebe11d472350b9a1582df --modulos test_readme_sandbox_sed`: `vermelho: base=436483d2f3c8 head=37d8e7d485a7`; contagem: não prova (passa na base)=7; prova (asserção)=2; prova (exceção)=1. Os 7 que passam na base são do leitor sobre texto sintético, sem depender do README.
- CI do head: `gh pr checks 1314` verde fora `bateria (espera parecer)`, pendente como esperado antes do parecer.

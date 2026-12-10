---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-adr-0019-publicacao
commit: 4703ce8d35b61cd229f6c88d937d29b1ad2a8c80
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 adr-0019-publicacao (PR 1335, E1.1039)

- ci: 4703ce8d35b61cd229f6c88d937d29b1ad2a8c80 verde

CI do PR 1335 no head (`gh pr checks 1335`, `headRefOid` = 4703ce8d): tudo `pass` (bateria: pareceres, passos, python 3.14, suíte verde, verificações longas; catraca e catraca (conferência); instalação; suíte partes 1 a 10; teto de pulados; árvore já provada), fora `bateria (espera parecer)` pendente, que espera este parecer. Só `skipping` as tarefas de push na develop.

Escopo (classe T): diff 45603a33..4703ce8d = `docs/adr/0019-parecer-como-status.md` (+30 -1, só texto) e `changelog.d/v049-adr-0019-publicacao.md`. Nada em `docs/regras/`, `tests/config.json`, código, guarda ou mutante; por isso não há vermelho antes do verde nem mutante a rodar (não há teste novo nem linha de guarda mudada).

## Critério → teste → resultado
Os critérios são as condições CA1 a CA6 do desenho `docs/arquitetura/catraca-aprovado-forjado.md` (DECISÃO DO DONO 08/12 15:36, D-1 = a); a conferência é de fidelidade do texto, lida contra o desenho.
| Critério | Teste / conferência | Fronteira protegida | Resultado |
|---|---|---|---|
| CA1 status da dona prova a autoria (lista positiva da base, nunca HEAD_REPO nem bot; sha do `commit:`; `target_url` neste PR; frontmatter e sha256 iguais; ancestral do head e não da base; contexto/pasta/tipo; autor e committer não lidos) | leitura do texto contra A1 a A7 e "Que prova..." do desenho | conta errada, PR errado, texto editado, base trazida | fiel |
| CA2 três valores (espera rc 3, defeito rc 1, leitura falha rc 1 "rode de novo"; reprovado não passa pela conferência) | contra A1, A7, A8 e "Na catraca" | API truncada ou fora da forma nunca vira espera nem verde | fiel |
| CA3 ordem do portão (publicar antes de commitar, `commit:` = head, plugin carregado) | contra "No envio do parecer" e a ADR, "Código confiável" (existe, linha 31) | recusa do `publicar` não commita | fiel |
| CA4 script sem token, passo lê a API, `--publicacoes`, `env -u` fica | contra "O script segue sem token" | menor privilégio | fiel |
| CA5 não antecipa a virada (lista fechada fora; P8 tira o modo; PR-2 e PR-4 saem com ele) | contra "Vida útil" | sem antecipar o G2 | fiel |
| CA6 transição (espera até publicar; PR-4 com no máximo 2 PRs abertos, sem lista de exceção) | contra "Transição" | sem mecanismo de transição | fiel |
| Limites e "Afrouxa? não" (PR-1, 2 e 4 tocam `PROTEGIDOS`, rótulo por arquivo) | contra "Afrouxa" e `PROTEGIDOS` em `tests/catraca.py:48` | não tira texto de `docs/regras/`, de `tests/config.json` nem de controle; só acrescenta | fiel, não afrouxa |
| Critério de reversão e "reabre se" da D-1 | comparação literal com o desenho | 2 PRs; 1 em 10 rodadas; P6 com data anterior ao PR-4 | idêntico |
| Vigência só com o parecer de segurança deste PR | texto "Estado da emenda" | emenda não vale sem o parecer | presente; a validade depende do parecer do `security-engineer` |

## Execução à mão (só o que o diff alcança), `FORGE_SUITE_PROCS=1`, `python3 -m unittest`
- `forge-check docs --base develop`: `docs: ok`, rc=0.
- `tests.test_forge.NotaSquashNaDevelop` (lê esta ADR): Ran 1 test, OK.
- `tests.test_forge_pareceres` (cita a ADR 0019): Ran 186 tests, OK.
- `tests.test_changelog` (fragmento em `changelog.d/`): Ran 102 tests, OK.
A suíte inteira fica no CI (acima).

## Observações sem bloqueio
- A emenda cita `tests/test_catraca_autoria.py` (A1 a A8) e `tests/mutantes/v049-e1819-*.json`, que ainda não existem: entram nos PR-1 e PR-4 (o texto diz "caem antes do PR-4"). Sem efeito neste corte, que é só texto.
- A tabela "Leituras (emenda CA)" nasce `pendente` com data `AAAA-MM-DD`, como a da ADR; sem leitura a fazer agora.

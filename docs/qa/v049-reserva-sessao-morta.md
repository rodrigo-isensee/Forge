---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-reserva-sessao-morta
commit: 0282769a874cea2678521940d5e3f098b49cc2d0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-reserva-sessao-morta (I-241)

- ci: 0282769a874cea2678521940d5e3f098b49cc2d0 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Reserva de outro namespace com vida de mais de meia hora sai para interrompidos (com brief) | `tests/test_agentes_namespace_morto.py` (16 testes) + mutantes M1 a M5, M13 | limite `agora - vida >= VIDA_S` | passou |
| Sessão viva (mesmo namespace, pid existente) e vida recente ficam | mesmo módulo; M3, M4 | logo antes do limite | passou |
| Sem `vida`, vida malformada (bool, não finita) ou no futuro ficam | mesmo módulo; M6, M7, M11 | vazio, tipo errado, futuro | passou |
| Registro sem `pidns` fica | mesmo módulo; M12 | vazio | passou |
| Sandbox com `/proc` de fora não libera nada (`proc_proprio` falso) | `/proc` falso, sem pulo condicional; M5, M8, M9 | `/proc` alheio | passou |
| Cada evento regrava `vida` só nos registros do próprio namespace | mesmo módulo; M10 | namespace alheio não é carimbado | passou |
| Specs antigas realinhadas (`sessao_morta(a, agora)`) | `trava-agente-morto` M1 e `v0479-bp3-s3-registro` M1 a M3 | chamada com `agora` | passou |

## Cenários e resultado real
- Teste do módulo novo, rodado só ele (`python3 -m unittest tests.test_agentes_namespace_morto`): `Ran 16 tests ... OK`.
- Mutantes da spec do item, carga abaixo de 8 conferida antes de cada rodada (`bin/forge-mutante tests/mutantes/v049-reserva-sessao-morta.json tests/mutantes/v049-reserva-sessao-morta-2.json`): `rev=d50e238c022a`, M1 a M13 `morreu`, nenhum sobrevivente.
- Specs antigas realinhadas, uma por vez: `trava-agente-morto` M1 a M8 `morreu`; `v0479-bp3-s3-registro` M1 a M15 `morreu` (M15 por erro do teste sob o mutante, com o controle verde, vale como morto).
- Cobertura de guarda (`bin/forge-mutante --cobertura --base 37d3e9768bbc`): linhas 376, 378, 385, 396, 399, 400, 448 e 720 cobertas por mutante declarado; nenhuma linha de guarda mudada sem mutante.
- Vermelho antes do verde: o autor registrou o dele; os mutantes M1 a M13 mortos provam que os testes caem sem a regra. Não rodei `forge-testes --vermelho` (ordem de trabalho leve).
- Risco declarado aceito: dois containers vivos no mesmo clone (o registro do outro sai após meia hora sem evento, caso extremo; segurança aprovou no parecer dela).
- Não rodei a suíte inteira; o CI do `Revisar-sha` basta (check-runs do commit: 21 verdes, 5 `skipped` de job só da develop, nenhum falho). `bateria`, `bateria (pareceres)` e `catraca` esperam o parecer.
- Acessibilidade e E2E: não se aplicam (hook de Python, sem tela).

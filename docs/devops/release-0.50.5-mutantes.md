---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-mutantes
commit: 86350dfc397c3246f356402abe9436b1eb6c2a86
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: release-0.50.5 (mutantes das três guardas, PR 1672)

## Detalhes
Aprovado, sem achado. Afrouxamento real: não.

- ci: 86350dfc397c3246f356402abe9436b1eb6c2a86 verde

Lido do run 51322548151 (CI) e 51322548173 (Catraca), os dois concluídos com sucesso no Revisar-sha. No head f6e71cf, que só acrescenta os pareceres de review, QA e segurança, todos os checks executados também passaram, `bateria` e `catraca` inclusive.

### Pipeline, release e promoção
- O diff são dois arquivos em `tests/`: a spec nova em `tests/mutantes/` (três mutantes) e um teste em `tests/test_forge_copia_deps.py`. Não toca `.github/`, `bin/`, `hooks/`, `scripts/`, `migrations/`, `templates/`, `docs/regras/`, `Dockerfile*` ou `compose*`.
- A spec entra na matriz de `mutação (specs do diff)`, job que reprova com mutante sobrevivente; passou. O texto trocado de cada um dos três mutantes ocorre uma única vez no arquivo alvo.

### Versão para a homolog
- Pronta, sim: 0.50.5 em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`, seção 0.50.5 no `CHANGELOG.md`, `[Não publicado]` vazio e `changelog.d/` só com o README. O PR não precisa de fragmento.
- `scripts/promover-homolog.py --conferir-ref` num commit simulado do merge (árvore do Revisar-sha) lê versão, CHANGELOG, retro e os 102 pareceres da promoção em ordem.
- Ainda barra a promoção, fora deste diff: os pareceres de review e de QA da leva (`docs/reviews/release-0.50.5.md` e `docs/qa/release-0.50.5.md`, no 7658e35) ficam desatualizados pela spec nova e pedem revalidação do delta no head da develop depois do merge; e falta a linha de entrega conferida desse head.

## Custo e rollback
Uma perna a mais na mutação do PR (15 s no run lido), sem recurso novo (`R-CUSTO`). Volta: reverter o commit dos testes; nada em produção muda.

---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-sobre-s1
commit: ef7853a4e9df704111a58525ccbeccda2b471372
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (PR 1440, GERADOR-BRIEF-SOBRE-BRANCH S-1, E1.1858)

Parecer completo, sem parecer de QA anterior na branch, contra a develop (Base-sha 506a8c88). Código testado no `Revisar-sha` dee9a66b; o head 90c1dd36 só acrescenta o parecer de segurança (`docs/security/v049-brief-sobre-s1.md`), e o head d5054c7f o de review, sem código novo (compare dee9a66b..d5054c7f: dois arquivos em `docs/`). Sem especificação de UX: as obrigações são as do S-1 do desenho E1.1288 e da C8 (lista positiva de etapa, uma ocorrência na linha da `Branch:`). Contagem por severidade: crítica 0, alta 0, média 0, baixa 0.

- ci: ef7853a4e9df704111a58525ccbeccda2b471372 verde

## Revalidação (E1.1938, head ef7853a4)

Delta desde dee9a66b: merge da develop 20f18744 sem rebase; única resolução à mão em `bin/forge-testes` (tupla `FORGE_CHECK`). Conferido por mim: o diff do PR contra a develop continua com 9 arquivos, e em `bin/forge-testes` é só `+"test_brief_sobre"` depois de `"test_publicar_sonda_s1"`, mantendo `test_entrega_brief_nao_selado` da develop; cada nome aparece uma vez. O único commit depois (29bc7620) é o parecer de review: `forge-check parecer delta docs/qa/v049-brief-sobre-s1.md` no head 29bc7620 diz "nenhum arquivo do domínio mudou" e "revalida: não". `python3 -I -m unittest discover -s tests -p test_brief_sobre.py` no head: 13 testes, OK. `gh pr checks 1440` no 29bc7620: todos verdes (suíte 1/10 a 10/10, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (passos)`, `bateria (pareceres)`, `instalação`, `árvore já provada na develop`, `teto de pulados`, `catraca (conferência)`); só pendem `bateria (espera parecer)` e os jobs de push na develop, pulados. Vermelho, mutantes e cobertura abaixo valem: `bin/forge-check` e os testes não mudaram no PR desde o código testado. Contagem por severidade: crítica 0, alta 0, média 0, baixa 0. Veredito: aprovado.

CI do `commit:` lido em `gh api commits/dee9a66b…/check-runs`: suíte 1/10 a 10/10 (3.12), `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (passos)`, `instalação (python 3.14)`, `árvore já provada na develop`, `teto de pulados` e `catraca (conferência)` verdes; sem linha de suíte local (decisão do dono de 13/12).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S-1: brief sem `Sobre:` não muda | `test_controle_sem_sobre_nao_cita_sobre` (CT-1) | campo ausente | passou (verde na base e no head) |
| S-1: `Sobre:` válido é aceito | `test_controle_sobre_valido_e_aceito` (CT-2) | P aberta, fora da develop | passou (verde na base e no head) |
| S-1: forma da branch por lista positiva | `test_forma_invalida_reprova`, `test_forma_reprova_pelo_ramo_da_forma` (CT-3, C3) | fora de `BRANCH_DO_ITEM` ou do `check-ref-format` | passou; vermelho na base |
| S-1: `origin/<Sobre>` existe | `test_sobre_inexistente_em_origin_reprova` (CT-4) | ref remota ausente | passou; vermelho na base |
| S-1: P já na base reprova | `test_sobre_ja_na_develop_reprova` (CT-5) | P ancestral de `origin/<Base>` | passou; vermelho na base |
| S-1: sem `origin/<Base>` reprova | `test_sobre_sem_origin_da_base_reprova` | ref da base ausente (falha fechada) | passou; vermelho na base |
| C1: etapa de branch inteira com `Sobre:` | `test_c1_etapa_de_branch_inteira_com_sobre_reprova` (CT-6) e controle CT-7 | pr, merge-integracao, pedido-de-merge-ao-dono | passou; vermelho na base; o controle sem `Sobre:` não cita o campo |
| C8 (A7): etapa por lista positiva | `test_c8_sobre_fora_da_etapa_codigo_reprova` | etapa ausente, `ato-github`, futura | passou; vermelho na base |
| C8 (A8): uma ocorrência, na linha da `Branch:` | `test_c8_duas_ocorrencias_reprovam`, `test_c8_sobre_fora_da_linha_da_branch_reprova` | duplicada e fora da linha | passou; vermelho na base |
| S-2 (controle): sem `Sobre:` o selo recalcula o Base-sha da develop | `test_controle_sem_sobre_o_selo_recalcula_o_base_sha_da_develop` (CT-8) | comportamento de hoje | passou (verde na base e no head) |

CT-9 a CT-12 (S-2) ficam fora deste PR por desenho (saem no PR do S-2); não há teste pulado no arquivo.

## Cenários e resultado real

**Vermelho antes do verde** (`bin/forge-testes --vermelho origin/develop --modulos test_brief_sobre`, no head 90c1dd36, cujo código é o do dee9a66b):
```
vermelho: base=506a8c884987 head=90c1dd365a30 módulos=test_brief_sobre (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-brief-sobre-s1.md, docs/security/v049-brief-sobre-s1.md
contagem: não prova (passa na base)=4; prova (asserção)=9
```
Os 9 testes de regra provam (H=ok, B=falha); os 4 que passam na base são os controles CT-1, CT-2, CT-7 e CT-8, que guardam o comportamento que não pode mudar.

**Mutantes** (`bin/forge-mutante tests/mutantes/v049-brief-sobre-s1.json tests/mutantes/v049-brief-sobre-s1-2.json`, rev=90c1dd365a30): todos os 11 mortos (bin/forge-check:11340, 11344, 11347 ×2, 11349 ×2, 11351, 11353, 11355, 11357, 11359); nenhum sobrevivente, nenhum equivalente declarado.

**Cobertura dos mutantes contra o diff** (`bin/forge-mutante --cobertura --base 506a8c88`): toda condição Python mudada em `reprova_do_sobre` aparece como `coberta`; a única linha sem `coberta` é a de cabeçalho `base=… mb=… rev=…`. Sem achado de lista incompleta (AR-1).

**Ramo de falha de guarda sem teste (AR-2):** cada `elif` de `reprova_do_sobre` (forma, igual à Branch, etapa, sem origin/Sobre, sem origin/Base, já na base, duas ocorrências) tem teste de comportamento e mutante; o caso "igual à Branch" é o da linha 11351, morto por `test_forma_invalida_reprova`.

**Diff conferido:** `bin/forge-check` (+37, só reprova; offline, git de leitura), `bin/forge-testes` (+1, módulo na lista FORGE_CHECK), `changelog.d/` e os testes e specs de mutantes. Nenhum caminho de aceite novo.

**Fora do alcance:** acessibilidade, E2E de navegador e API não se aplicam (CLI do Forge, sem UX).

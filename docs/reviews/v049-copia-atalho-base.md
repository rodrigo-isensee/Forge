---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 357ddab3fb989661df97d9755319a7d98b6f32af
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-copia-atalho-base (PR 1556, E1.2481)

## Achados
- A1 (recomendado) scripts/jarvis:75 · a guarda do `grep -qF '"--atualizar"'` não tem caso real: a forge-copia vem do mesmo plugin que o atalho (o próprio arquivo diz isso no C10b, :164) e o teste dela lê o texto da fonte; troque por `[ -x "$ferramenta" ] || return 0`, como o limpar_ao_fechar (:178).
- A2 (recomendado) scripts/jarvis:72 · as três guardas de projeto (:72-74) repetem as do limpar_ao_fechar (:178-180), e o desenho (E1.2177, item 3) pede reaproveitar a chamada do fechar; extraia um ajudante comum no próximo corte que tocar o atalho (C3 ou C7).
- A3 (recomendado) scripts/jarvis:91 · repete o `tmux has-session` da linha 90; um só `if` com `atualizar_plugin; atualizar_base` no ramo de abertura diz o mesmo com uma consulta só (o mutante da reanexação muda de texto junto).

## Sondas

## Parecer
Aprovado. O diff faz o que o C4 do desenho (`docs/arquitetura/copia-leve-disco.md`, tabela de cortes e linhas C3/C4 dos ataques) pede, sem mais: o atalho chama `forge-copia base --atualizar` do próprio plugin, num `python3 -I`, com `timeout 120`, entrada `/dev/null`, saída no registro, `|| rc=$?` e uma linha com os segundos; a falha (teto, rc 2 do sandbox, rc 1 do origin privado, O3) só avisa e a sessão abre com o código do claude. Roda uma vez por abertura, nunca ao reanexar nem na volta dentro do tmux (`FORGE_ABERTURA_FEITA`), só num projeto e na raiz do git. `FORGE_BASE` é validado como o `FORGE_LIMPEZA` (rc 2 antes de abrir).

Arquivos fora da lista do brief do autor, julgados:
- `bin/forge-testes`: uma linha, o teste novo no mapa do `scripts/(jarvis|...)`; é o que liga o teste ao arquivo tocado (sem ela o `test_testes_tocados` cai). Faz parte do comportamento; correto.
- `README.md`: a frase nova descreve o comportamento implementado (uma vez, nunca ao reanexar, plugin, fora do sandbox, 120 s, registro, segundos, falha só avisa, `FORGE_BASE=0`). Coerente com o código e com a ajuda (`sed -n '2,15p'`, cabeçalho conferido).
- `tests/mutantes/v049-copia-leve-c4-2.json`: as guardas que passaram de 8 (o `case` do rc, o teto, a reanexação, a entrada vazia, o `-I`, a ajuda); cada uma com teste de comportamento. Nenhuma spec antiga editada.

Regras de leitura (`docs/engineering/praticas.md`): nomes claros e funções curtas; a duplicação vira A2, recomendado porque o desenho deixa o ajudante para os cortes seguintes e o comportamento está certo. `R-FLUXO`, `R-CUSTO` e `R-NEUTRO` sem ofensa no diff. Teto H1: 38 linhas de código, dentro de 150. Commits em Conventional Commits, um por passo.

Ferramentas, citadas e não refeitas: `shellcheck scripts/jarvis` limpo (rodei na cópia, igual ao parecer de devops); `python3 -m unittest tests.test_jarvis_base_abertura` 15 testes OK na cópia; `bin/forge-mutante --cobertura --base 24332a38` com toda guarda do diff coberta (`scripts/jarvis:66,69,72,73,74,75,81,91`). A mutação local foi recusada pelo semáforo da máquina (carga acima do teto); vale o CI, com os dois jobs `mutação (specs do diff)` das duas specs de `tests/mutantes/v049-copia-leve-c4*.json` verdes no head.

Segurança e devops: cito o parecer de devops (`docs/devops/v049-copia-atalho-base.md`, aprovado; o `timeout -k` é o A1 dele, não repito). O caminho da ferramenta só do plugin, nunca de work tree nem do PATH, e o `-I` têm teste e mutante.

CI: o run do `Revisar-sha` foi cancelado pelo envio do parecer de devops; o descendente 7b5e6c58 só acrescenta `docs/devops/v049-copia-atalho-base.md` e tem o CI completo verde (suíte 1 a 10, bateria 3.14, instalação, mutação, catraca), fora `bateria (espera parecer)`, que espera os pareceres.

- ci: 357ddab3fb989661df97d9755319a7d98b6f32af verde via 7b5e6c586ef87854b392de9d50fb3bf3f5747e72

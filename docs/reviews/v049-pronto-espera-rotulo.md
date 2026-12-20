---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pronto-espera-rotulo
commit: ecad8fd06a7ccf1d5e257f0ecc18ae06797867ef
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (PR 1612, E1.3029)

Escopo: `bin/forge_pronto.py` (`conferir`, linhas 97-118, e a docstring do módulo), `tests/test_forge_pronto.py` (4 testes novos), a spec nova `tests/mutantes/v049-pronto-espera-rotulo.json` e o `de` de 5 mutantes antigos realinhado em `tests/mutantes/v0481-d2-resto*.json` (AR-12), fragmento em `changelog.d/`. Classe C (sensível da catraca). Tamanho: cerca de 25 linhas de código, dentro do H1.

## Achados
- A1 (recomendado) bin/forge-check:13875 · a ajuda do `forge-check pronto` segue em "rc 0 passa, 1 reprova, 2 não verificável" e a docstring de `cmd_pronto` (bin/forge-check:1326) em "Saída 0 ou 1; 2"; falta a saída 3 da espera do rótulo (classe AR-9). Cartão depois do merge.

## Sondas

## Parecer
Aprovado. A mudança faz o que a etapa E1.3026 pede: o passo `testes` que sai 3 (o `desfecho` de `bin/forge-testes`, testes verdes e a catraca só pedindo o rótulo do dono) vira "espera" e o pronto sai 3; a saída 1 dos testes segue reprovando; um passo que não seja `testes` e saia 3 segue reprovado (a espera é por nome exato do passo, não só pelo código); reprovada vence não verificável, que vence a espera, e nenhuma vira 0. Na espera, o fim da saída do passo continua no stderr, com a violação da catraca (o arquivo protegido do diff).

Desvio do brief conferido e correto: o modo `pr-texto` de `tests/catraca.py` termina em `return 1 if viol else 0` (a função `espera` só é chamada no modo `regras` e no `pareceres`), então a única espera real que chega ao pronto é a do passo `testes`.

Afrouxamento real: não há. Antes, o `testes` em 3 dava rc 1; agora dá rc 3, que continua fora do 0. O único consumidor do código de saída, `prova_do_pronto` (bin/forge-check:13071-13074), reprova qualquer rc diferente de 0 ("pendente: D2 vermelho"). A linha final da espera diz "não é verde" e nunca "tudo passou". O que muda é só o texto e o código ao autor, que agora distingue "falta o rótulo do dono" de defeito.

Checklist (leitura): nomes claros (`ESPERA_DO_ROTULO`, `PASSO_DOS_TESTES`), sem duplicação; testes com subprocesso em `python -I` e sem herdar ambiente do CI (AR-4); spec nova com uma guarda por linha mudada, e `forge-mutante --cobertura --base 9fc80bf2d` dá "coberta" nas linhas 97, 99, 103, 117 e 118; `forge-mutante --conferir --base 9fc80bf2d`: "o trecho de cada spec do diff está no lugar"; `tests.test_forge_mutante.ConferirTodas` OK (AR-12). Mutação: o `forge-mutante` recusou rodar pela carga da máquina (semáforo acima do teto); apliquei à mão cada troca das 4 specs do diff e rodei os testes declarados: 8/8 da spec nova e os 15 de `v0481-d2-resto*.json` mortos; o CI também dá verde nos 4 jobs "mutação (specs do diff)". `tests.test_forge_pronto`: 47 testes OK.

- ci: ecad8fd06a7ccf1d5e257f0ecc18ae06797867ef verde
  (gh pr checks 1612: todos os checks pass fora de `bateria (espera parecer)`, que aguarda os pareceres.)

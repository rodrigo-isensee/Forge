---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-piso-e-espera
commit: e6e6d153d884625f748fc208ee49c9e5774e1edf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049-vigiar-ci-piso-e-espera (PR 1840, E1.4134)

1.ª rodada do code review no head e6e6d153, base 46091863 (develop), em cópia de revisão própria, por instância que não é a autora.

- ci: e6e6d153d884625f748fc208ee49c9e5774e1edf verde
- ci, detalhe: `gh pr checks 1840` com as 10 partes da suíte, as 3 pernas de mutação das specs do diff, passos, verificações longas, python 3.14, instalação, teto de pulados e catraca em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer
- testes do diff, rodados aqui: `tests/test_vigiar_ci.py`, 66 OK; `tests/test_vigiar_ci_manifesto.py`, 8 OK
- mutantes: 23 declarados em três specs, conferidos por leitura contra as guardas mudadas; a execução é a do CI, não repeti

## Os dois tetos
- **40 leituras sem check em andamento:** a conta só anda com algum check do CI no rollup e nenhum pendente; um check pendente ou a lista vazia a zera. A lista vazia segue com o teto dela, de 20 leituras.
- **720 no total:** conta toda leitura sem veredito, e não zera. É o teto do check que não termina. As 6 h valem para o intervalo padrão; com `--intervalo` menor, os dois prazos encolhem na proporção.
- **CI comum que demora a começar não vira incerto:** o job na fila aparece como QUEUED, que conta como em andamento. Na sonda, 60 leituras seguidas em QUEUED e depois verde deram `fim=verde`. No run 52125701548 deste PR, o maior vão sem job criado e por terminar foi de cerca de 1 s (15:00:31 a 15:00:32), contra 20 min do teto.
- **O que ainda pode dar incerto cedo:** um workflow que só nasce mais de 20 min depois de os outros terminarem. O corpo do PR já o traz no critério de reversão, e a saída nunca é verde.

## O código 4
Busquei `vigiar-ci`, `vigiar_ci` e `fim=` em `bin/`, `hooks/`, `scripts/`, `.github/`, `.githooks/`, `agents/`, `skills/`, `stacks/` e `templates/`: nenhum programa roda o vigia nem lê o código de saída dele. `bin/forge_estado.py` só o cita num comentário sobre o batimento. Quem o lança é a sessão, pela regra 6 de `skills/esperar-estado/SKILL.md`, que lê a linha `fim=`. Nada quebra.

## O guia fora do brief do autor
A mudança em `skills/esperar-estado/envio-longo.md` é necessária: o texto dizia "a espera não tem teto", o que passa a ser falso com este código, e é ali que a sessão aprende o que fazer com a saída. Está certa: os números, o código 4 e o `--exige` batem com o programa. Falta só o item na lista de saídas (A2).

## Resto do checklist
- Verde sem os obrigatórios: com ruleset vazio e proteção não lida, o verde vira `fim=incerto` na hora; o vermelho e o `--exige` seguem valendo, com teste. No clone do Forge o piso mantém a lista não vazia.
- Tamanho: 51 linhas tocadas em `bin/`, um comportamento, dentro do H1. Fragmento em `changelog.d/` presente.
- Neutralidade: nada de projeto nem dado pessoal no diff.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:365 · a conta da parcial também anda com tudo verde e `mergeable` UNKNOWN, sem exigido ausente: 39 parciais e 1 verde UNKNOWN saem `fim=incerto` e 4 sem dizer o que faltou (sonda). Contar só com `faltam` não vazio.
- A2 (recomendado) skills/esperar-estado/envio-longo.md:61 · a lista "Saída:" traz os códigos 0, 1, 2 e 3 e não o `fim=incerto` (4), explicado só nos parágrafos de cima. Incluir o 4 na lista.
- A3 (recomendado) tests/test_vigiar_ci.py:479 · o nome `..._segue_sem_teto` ficou falso, porque a lista parcial agora tem teto; a docstring já o corrige. Ao renomear, ajustar também `tests/mutantes/v052-vigia-rollup-vazio.json:35`.

## Parecer
Aprovado. O vigia deixa de dizer verde quando ninguém informou os obrigatórios e toda espera tem prazo, com teste de comportamento e CI do head verde fora do agregador que espera o parecer. O A1 exige que o exigido nasça já concluído depois de 31 a 39 leituras parciais seguidas, com o `mergeable` ainda não calculado; o efeito é um incerto a mais, nunca um verde falso. Os três viram cartão depois do merge.

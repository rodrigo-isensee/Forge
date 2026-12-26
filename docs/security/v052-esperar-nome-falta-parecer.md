---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-nome-falta-parecer
commit: 3b8e075742a92d3cbba3f14915fa8c231279ba45
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, nomes de espera do agregador na skill `esperar-estado` (E900.298, PR 1790)

**Há afrouxamento real: não.** Comparado com a develop bf9f6ddcc: só muda quando um laço de leitura para de esperar. Nenhum hook, workflow, regra com ID nem check exigido muda, e o reconhecimento dos nomes da `bateria` ficou mais estreito.

Gatilhos: nenhum (texto de skill, teste, spec de mutação e fragmento). Parecer exigido pela classe C.

- ci: 3b8e075742a92d3cbba3f14915fa8c231279ba45 verde

## Achados

## Sondas

## Respostas do brief
- **Algum teste de verdade, pendente ou vermelho, passa por espera e faz o laço sair antes da hora? Não, com os nomes que os workflows têm hoje.**
  - Comparei a decisão dos dois laços, develop e head, para os nomes de job e de status dos workflows e alguns parecidos (40 ao todo), cada um pendente ao lado de um check verde. Dos nomes que existem, só dois mudaram, os esperados: `bateria (suíte verde, falta parecer)` e `catraca (conferência verde, falta rótulo)`. Todo job de teste segue segurando o laço.
  - Esses dois nomes só nascem depois do trabalho feito: o agregador da `bateria` só o recebe com todos os jobs de que depende em sucesso (`.github/workflows/ci.yml:887`), e o da `catraca`, com a conferência em sucesso (`.github/workflows/catraca.yml:110`). Com teste vermelho, o nome é o exato, e o vermelho aparece.
  - Nome de espera ao lado de um teste pendente continua esperando (8); ao lado de uma falha, ou com o próprio agregador reprovado, sai 1; sozinho, sem nenhum verde, continua esperando.
  - Os nomes da `bateria` valem do início ao fim. Antes, qualquer nome terminado em `(espera parecer)` servia; agora não. Os do rótulo valem pelo parêntese inteiro, como já era; nenhum outro job dos workflows termina assim, e o teste novo compara a lista com a do `espera.yml`.
- **Quem confere os checks no merge continua lendo todos, sem depender deste laço? Sim.**
  - A `develop` exige no servidor `bateria`, `bateria (python 3.14)` e `catraca`, pelo nome exato; nome de espera não cobre nenhum deles.
  - O `forge-fechar` (`checks_do_head_verdes`, `bin/forge-fechar:1454`) e o `forge-check pr` (`checks_do_head`, `bin/forge-check:1817`) leem eles mesmos os checks do head e pedem cada exigido presente e verde. Nenhum dos dois chama a skill, e nenhum muda aqui.
  - A saída `3` manda relatar que falta parecer ou rótulo; nenhuma linha da tabela manda mesclar.
- **O laço executa algo vindo do nome do check? Não.** O programa segue literal, e a lista entra só como dado; a mudança é só na expressão que compara nomes.
- **As frases encurtadas da `SKILL.md` tiraram regra? Não.** Seguem lá a proibição do `kill -0`, a de reabrir o PR sozinho, o `rc=` no log e a repetição no teto.

## Provas e ferramentas
- CI do head: 23 checks verdes, 5 pulados por não serem de PR, nenhum vermelho; inclui as 10 partes da suíte, o teto de pulados, a catraca e a mutação da spec deste PR. Só o check exigido `bateria` espera os pareceres.
- Rodado aqui: `tests.test_esperar_estado` (33 testes, OK) e a comparação local acima, em dois idiomas do sistema; a expressão é a mesma nos dois arquivos.
- Riscos aceitos: nenhum. Varredura de segredos local não rodada (ferramenta ausente); o diff, lido inteiro, não traz credencial.

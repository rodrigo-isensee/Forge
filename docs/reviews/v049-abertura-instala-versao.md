---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-instala-versao
commit: 414fe0849d2d92527264cc0ec16c82a3ca9705d7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049, PR 1587 (PR-2 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO)

Escopo: `git diff 549cf8cf...414fe084` (5 commits, 6 arquivos), etapa E1.2775. Referência: a lista de ataques E1.2746, seção PR-2 (V2.1 a V2.8). Afrouxamento real: não. O PR só acrescenta conferências: o sha da tag em `tag_na_main` e o adiamento por fonte divergente em `catalogo`. O `de` do mutante da guarda `rc != 0` do `marketplace add` em `tests/mutantes/v047-sempre-atual-21.json` só ficou mais curto, com a mesma troca. A edição do claude falso no oráculo grava e lista o `gitCommitSha` e não muda nenhuma asserção. O QA a assumiu no commit 414fe084 (E1.2767).

## Achados
- A1 (bloqueante) bin/forge_sempre_atual.py:658 · V2.4c pela metade: no falhou:sha o update já pôs o commit não conferido e nada volta; na 2.ª abertura o escopo fica em_dia e vira a última boa em `bom` (S1, S2). O ataque pede a C-INI completa: volte à última boa ou barre o em_dia, com teste de duas aberturas.
- A2 (recomendado) bin/forge_sempre_atual.py:658 · O `self.sha_da_tag and` deixa a falha aberta: sem sha conferido, o commit instalado passa. Em produção o caminho é morto, porque `origem_conferida` sempre grava o sha antes. O teste da linha 1491 de tests/test_sempre_atual.py fixa esse ramo aberto. Tire a condição (assim a falha fecha) e esse teste.
- A3 (recomendado) tests/mutantes/v049-abertura-instala-versao.json:86 · A spec declara 16 mutantes num arquivo só. A regra de guardas do diff manda abrir `v049-abertura-instala-versao-2.json` depois do 8.º.
- A4 (recomendado) tests/test_sempre_atual.py:1436 · Falta o mutante V2.5 que a lista E1.2746 pede para o PR-2: aceitar a pasta do cache como prova. Hoje a prova vem da `plugin list` (`listar`). Falta um teste com a pasta `cache/forge/forge/<v>` presente e sem entrada em `installed_plugins.json`.

## Sondas
- S1 · tests: instalar_com_sha("b"*40, "a"*40) e depois ler installed_plugins.json · espera: escopo fora do commit não conferido (C-INI ou volta) · obtido: falhou:sha, mas o escopo project segue em 0.47.2 com o installPath novo, bom vazio, sem fixação
- S2 · a mesma rodada e, em seguida, rodar_dentro(p) de novo (2.ª abertura) · espera: o escopo não vira última boa sem o sha conferido · obtido: resultado em_dia, e estado bom grava project 0.47.2 como boa

## Parecer
**Reprovado** por A1. As guardas novas estão certas e bem testadas: o `rev-parse` com prazo, saída de 40 hex e falha fechada, e o V2.7 só com `rc != 0` e a recusa da CLI. Cada uma tem um mutante por operando, e os 16 morrem no CI. O V2.7 cumpre o ataque: o escopo fica `adiado:fonte-divergente`, o aviso cita o arquivo, os settings ficam byte a byte e não há `marketplace remove`. O V2.1, o V2.2, o V2.3 e o V2.4a já existiam e agora têm teste de comportamento e mutante.

O V2.4c (bloqueante na lista E1.2746) não fecha. A falha é registrada, mas o commit movido fica ativo no escopo e é promovido a última boa na abertura seguinte, sem nova conferência. A docstring do teste da linha 1487 diz "sem registro de versão nova", e a S2 mostra esse registro. A mudança pedida ao autor é de lógica: a falha de sha leva o escopo ao caminho de volta que já existe para a C-INI reprovada (`checar` e a volta à última boa), ou deixa marca no estado que impeça o `em_dia` de promover o commit. Em qualquer dos dois, o teste roda duas aberturas.

Tamanho: 16 linhas de produção em `bin/forge_sempre_atual.py`, dentro do teto H1, com um comportamento só. A suíte inteira não foi rerrodada (o CI do head está verde). Rodei localmente os testes novos: `AberturaInstalaATag` e `OrigemDaTag` deram 20 OK. V2.6 sem rede nova: o `rev-parse` é local, sob `PRAZO_LEITURA`. V2.8 (baixa) fica fora deste PR, como a lista permite.

- ci: 414fe0849d2d92527264cc0ec16c82a3ca9705d7 verde
gh pr checks 1587 no head: tudo pass, fora `bateria (espera parecer)` pendente; instalação e mutação das duas specs incluídas.

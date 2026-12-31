---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-selo-cobre-modulos
commit: 7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, o selo do resultado cobre os módulos (PR 2043, E900.1433)

## Rodada anterior: reprovado no head `abeb9273992236b72837c28d193d5557583c4763`
O texto integral está no histórico deste arquivo. Os achados eram:

1. **A1, bloqueante:** o mutante que tira o nome do módulo do selo sobrevivia no CI. Faltava o caso que só renomeia um módulo, sem mudar conteúdo nem posição.
2. **A2, bloqueante:** `os.walk` sem `onerror` engolia o erro de listagem, e a pasta que não se lista dava um selo que se repete, em vez do sorteado que o PR promete.
3. **A3, recomendado:** o `__pycache__` criado dentro de um módulo em forma de pasta mudava o selo.
4. **A4, recomendado:** o item 2 e a F5 da ADR 0018 diziam que o `Gravado-por` era só o sha256 do `forge-check`.

O que aquela rodada conferiu e o delta não mudou:

- **Efeito único:** quem grava e quem lê o resultado e a autorização usam a mesma função. Registro antigo tem outro selo e é ignorado; concessão antiga deixa de valer. As duas recusas são fechadas.
- **Merge da develop:** sem resolução manual, e os módulos que vieram nele entram no selo pelo padrão de nome.

## Revalidação no head `7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73`
Delta lido: de `abeb9273992236b72837c28d193d5557583c4763` a `7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73`, pelo `forge-check parecer delta`: cinco arquivos, sem merge no intervalo.

- **A1 fechado.** `test_so_renomear_um_modulo_muda_o_selo` só troca o nome e afirma que a posição na ordem é a mesma. O mutante aponta para ele, e a mutação do CI está verde.
- **A2 fechado.** `dentro_do_modulo` levanta o erro de listagem, na pasta do módulo e nas de dentro (S1 e S2), e só `NotADirectoryError`, o caso do módulo que é arquivo, passa. As duas metades da condição têm mutante e teste.
- **A3 fechado.** O `__pycache__` fica fora do selo, com teste, mutante e a exceção escrita na docstring e no fragmento.
- **A4 fechado.** O item 2 e a F5 dizem que o selo cobre os módulos. A F5 e o fragmento dizem também que gravar de novo a concessão exige mensagem nova do dono, o que confere com o item 1 da ADR.
- **Defeito novo:** nenhum achado. Fora o `__pycache__`, o conteúdo da pasta segue no selo, inclusive o da subpasta (S4). O que passou a levantar erro cai no selo sorteado, que recusa.
- **Limite do `__pycache__`:** um compilado adulterado ali não muda o selo. O PR o declara, ele já vale para o `bin/__pycache__`, e hoje não há módulo em pasta.
- **Tempo:** mediana de 0,79 ms por selo em 30 medidas, contra 0,87 ms na rodada anterior; sem piora visível no hook.

## Sondas
- S1 · pasta `bin/forge_check_provas/` com o `os.scandir` dela trocado por `PermissionError` (falha simulada); selo calculado duas vezes · espera: dois selos sorteados, diferentes · obtido: diferentes
- S2 · a mesma falha simulada só na subpasta do módulo · espera: dois selos sorteados, diferentes · obtido: diferentes
- S3 · `__pycache__` com um arquivo dentro, criado na pasta do módulo · espera: o mesmo selo · obtido: o mesmo selo
- S4 · arquivo novo na subpasta do módulo · espera: selo diferente · obtido: diferente
- S5 · módulo que é link para um alvo que não existe · espera: dois selos sorteados, diferentes · obtido: diferentes

## Parecer
**Aprovado.** Os quatro achados estão fechados e o conserto não trouxe defeito novo.

- **Testes tocados:** `SeloCobreOsModulos`, `test_autorizacao` e `test_autorizacao_gravar`: 82 testes, OK.
- **Mutantes:** `forge-mutante --cobertura` sobre o delta dá as duas condições novas como cobertas; a prova de que caem é a do CI, verde.
- **Não verificado:** a pasta ilegível com permissão real. A máquina da revisão roda como root, e a falha foi simulada.

afrouxamento real: não. O selo novo contém o arquivo principal, que era tudo o que o antigo cobria, e só acrescenta conteúdo; nada que era recusado na `develop` passa a ser aceito. Deixar o `__pycache__` de fora não tira cobertura que existisse nela. A catraca pede o rótulo porque o PR muda `bin/forge-check`, que é arquivo de controle.

- ci: 7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73 verde

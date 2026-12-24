---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-d2-sem-pasta-temporaria
commit: 096e49eb50b226ab525b49b539599a68929353c9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049, teste do `-d2` sem a pasta temporária (E1.3562, PR 1691)

Aprovado, sem achado. Afrouxamento real: não.

## Gatilhos
Gatilhos: nenhum

O diff toca só `tests/test_pre_envio_brief.py` (fora de `PROTEGIDOS` de `tests/catraca.py`) e o fragmento em `changelog.d/`. Nenhum código executado pela fábrica muda.

## A conferência perdeu algum caso que antes reprovava?
Só o falso positivo que o PR quer tirar: o texto proibido dentro do próprio valor de `TMPDIR`.

- Os três textos proibidos são os mesmos de antes, agora em `tests/test_pre_envio_brief.py:102`, e o teste original segue chamando a conferência (linha 109).
- Só o valor literal de `TMPDIR` é trocado, por `<tmp>` (linhas 100 e 101). A troca não junta os trechos vizinhos, então não monta nem desfaz um `-d2`. O nome do arquivo de log e o resto do brief continuam conferidos.
- `TMPDIR` ausente, vazio ou `/` não tira nada do texto: a conferência fica igual à anterior.
- O caso novo não é vazio: exige a pasta no brief (linha 118) e prova que ` -d2` e ` --d2` injetados reprovam (linhas 120 a 124).

Resíduo sem caminho de ataque: um brief com `-d2` escrito só dentro do valor de `TMPDIR` passa. Esse valor é do ambiente de quem roda o teste, e ali o texto é nome de pasta, não opção de comando.

## Provas executadas
- Classe `Gerar` no head: 10 testes, OK; de novo com `TMPDIR` numa pasta `forge-partes-d2aeg98i`: 10 testes, OK.
- Conferência chamada com `TMPDIR` ausente, vazio, `/`, `/x/`, relativo com `-d2` e absoluto com `-d2`: nos seis, o brief limpo passa e cada um dos quatro acréscimos (` -d2`, ` --d2` e os outros dois textos proibidos) reprova.
- Suíte inteira: CI do head, 10 partes verdes, com a instalação e as verificações longas; pendente só `bateria`, que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática, testes locais afetados e CI; nenhuma varredura nova, porque não há código de produção, dependência nem configuração no diff.

---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-destino
commit: 9f307710a65747d867d50de5d87aed36a0599924
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049-forge-init-destino (E1.4063, PR 1828)

- ci: 9f307710a65747d867d50de5d87aed36a0599924 verde

`gh pr checks 1828` no head: tudo `pass`, fora os `skipping` de push na develop e a `bateria (espera parecer)` pendente.

O código se comporta como o pedido nos cenários rodados. Reprova por falta de prova de uma linha de guarda.

## Achados
- A1 (bloqueante) bin/forge-init:52 · Linha de guarda sem mutante e sem teste: sem o `-P` na procura do repositório, os 7 testes passam e o comportamento da conferência muda. Falta um teste que caia sem o `-P` e o mutante dele.
- A2 (recomendado) bin/forge-init:61 · Em terminal sem localidade UTF-8, a recusa nova mostra o caminho com acento em forma escapada, difícil de ler para quem não programa; colado no terminal, o caminho funciona.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Instalação comum igual à da develop | comparação em pasta descartável, HOME falso | projeto novo, pasta sem git, com git, subpasta, já instalado, anterior ao `.forge/`, com settings, espaço, acento | passou: 88 pares, 0 diferenças |
| Recusa antes de gravar, código 2 | `tests/test_forge_init_destino.py` | link no destino e no settings local | passou |
| O passo da recusa funciona | passo da mensagem seguido em pasta descartável | espaço, acento, apóstrofo, `LANG=C` e `C.UTF-8` | passou; ver o segundo achado |
| Atalho fora de repositório segue aceito | `tests/test_forge_init_destino.py` | sem repositório em volta | passou |
| Cada linha de guarda com mutante que morre | mutantes declarados e dois a mais | linhas mudadas do `bin/forge-init` | falhou: ver o primeiro achado |

## Cenários e resultado real
- Comparação: base `91917c8cd` contra o head, cada cenário nos modos padrão, `--forcar`, `--sem-versionar` e `--sem-sandbox`, com e sem o sandbox pronto; espaço e acento também em `LANG=C`. Comparados código de saída, saídas, arquivos (conteúdo e modo), configuração do git e HOME. `total 88 diferentes 0 rc(base,head) {(0, 0): 86, (2, 2): 2}`.
- Recusa nova: a mensagem diz o que houve, o passo e que nada mudou. Seguido o passo, o código é 0. Vale também com barra final, `/.`, caminho relativo e sem argumento.
- Recusa do settings local: trocado o link por arquivo ou pasta comum, como a mensagem manda, a instalação segue com código 0.

## Provas
- Testes do PR: `python3 -m unittest tests.test_forge_init_destino`: `Ran 7 tests`, `OK`.
- Vermelho (`bin/forge-testes --vermelho 91917c8cd01416cb86b49a5623bd14e5f0d0a895 --modulos test_forge_init_destino`):
  `vermelho: base=91917c8cd014 head=9f307710a657 módulos=test_forge_init_destino (restrito por --modulos)`;
  `revertidos à base: bin/forge-init, changelog.d/v049-forge-init-destino.md`;
  `contagem: não prova (passa na base)=4; prova (asserção)=2; prova (exceção)=1`.
- Mutantes declarados, no job de mutação do CI do head (`tests/mutantes/v049-forge-init-destino.json`): os 8 `morreu` (um deles por erro do teste). A rodada local foi recusada duas vezes pelo teto de CPU da máquina; não foi repetida por fora da ferramenta.
- `bin/forge-mutante --cobertura --base 91917c8c…`: as linhas que a ferramenta lista estão cobertas; ela não lista a linha 52 nem a 59.
- Dois mutantes a mais, em cópia descartável, rodando o módulo do PR: a linha 52 sem o `-P` sobreviveu (`Ran 7 tests`, `OK`) e não é equivalente; a subida do laço (linha 59 em diante) interrompida morreu (`failures=1`).
- Carga (`cpu.stat` do cgroup, sem `cpu.pressure`): `throttled_usec` 66112045971 no meio da rodada e 67966941733 ao fim da comparação; a leitura do início não foi feita. Nenhum resultado aqui é medida de velocidade.

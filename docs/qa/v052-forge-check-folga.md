---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-forge-check-folga
commit: af2fdefccee0c78d0799bc72f10f8502a65a94f8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, E900.1280 (leitura de custo da transcrição em módulo próprio)

Só movimento de código: a leitura de cada linha sai de `bin/forge-check` para `bin/forge_check_transcript.py`. Base `8a868fa30419639c5442d002aaf29ddb0b61013c`. Sem defeito no diff.

afrouxamento real: não. O código movido só lê e soma a transcrição, não decide veredito, e o módulo novo cai no prefixo protegido `bin/forge_check_` de `tests/catraca.py`, que já existia.

- ci: af2fdefccee0c78d0799bc72f10f8502a65a94f8 verde

Comentário: run 52834286234, com as 10 partes da suíte, as duas specs de mutação, a instalação e a bateria de passos verdes; pendentes só os checks que esperam parecer ou rótulo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesma saída e mesmo código que a base, transcrições sintéticas | CT-01 | vazio, linha quebrada, ausente, ilegível | passou |
| Mesma saída e mesmo código que a base, transcrição real | CT-02 | volume com subagentes | passou |
| Instalação só com o `bin/` acha o módulo | CT-03 | outra pasta e link | passou |
| Módulo ausente não passa calado | CT-04 | instalação incompleta | passou |
| Regras da leitura de cada linha | CT-05 | tipos fora da forma | passou |

## Cenários e resultado real
- CT-01: base e head extraídos lado a lado; `transcricao custo` com e sem `--entregas`, `--desde`/`--ate` e `--pedido`; casos cheio, vazio (pasta e arquivo), só linha quebrada, misto, ilegível, pasta sem `.jsonl`, ausente, sem alvo e dois com tipos fora da forma. stdout, stderr (em traceback, a última linha) e código iguais em todos: `diferencas_de_comando=0`; `ler_uso` e `custo_do_trecho` (o outro chamador da leitura) iguais.
- CT-02: cópia de uma sessão real com subagentes, centenas de arquivos, lida só no scratchpad e apagada depois: `custo`, `--entregas`, `--desde`, `ler_uso` e `custo_do_trecho` iguais.
- CT-03: só o `bin/` do head numa pasta à parte, chamada de outra pasta: direto, link absoluto, relativo, em cadeia e pelo `PATH`: rc=0 e uma saída só nos cinco.
- CT-04: sem o módulo ao lado: rc=2, `forge-check: bin/forge_check_transcript.py ausente ao lado do forge-check; nada feito`.
- CT-05: `python3 -m unittest tests.test_forge_check_transcript`: `Ran 11 tests`, `OK`.

## Vermelho antes do verde
Refatoração, sem correção nem regra nova. Os 11 testes novos dependem do módulo:

```
vermelho: base=8a868fa30419 head=af2fdefccee0 módulos=test_forge_check_transcript (restrito por --modulos)
contagem: prova (API ausente)=11
```

Rodado com o `forge-testes` de fora da cópia. O da própria cópia respondeu `não prova (passa na base)=11`: a pasta do script entra no `sys.path`, e o módulo novo, apagado da cópia da base, é achado na árvore do autor. O `forge-testes` não está no diff.

## Mutação
`bin/forge-mutante --cobertura --base 8a868fa30419639c5442d002aaf29ddb0b61013c`: rc=0, as linhas de condição do módulo aparecem como movidas ou cobertas pelos 29 mutantes das duas specs. A execução é a do CI no mesmo sha: `mutação (specs do diff)` verde nas duas.

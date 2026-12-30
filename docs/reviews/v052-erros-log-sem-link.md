---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-erros-log-sem-link
commit: 54d1e41e4320f3853ad036b1a7be0d3e0b3376b8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, o registro de erros só escreve em arquivo comum (E900.943, PR 1985)

## Achados
- A1 (recomendado) hooks/_comum.py:2608 · A permissão do arquivo novo é fixa (0666 menos a umask) e `anexar_ao_log` (hooks/agentes.py:1536) cria com 0600. Para `anexar_girando` servir também a ele sem abrir a permissão, falta receber o modo por parâmetro. Fica para quando os dois se juntarem.
- A2 (recomendado) hooks/_comum.py:2837 · Falta o espaço depois do `=` em `linha =" ".join(...)`; a linha da base o tinha. Só formato.

## Sondas

## Parecer
**Aprovado.** O registro de erros só grava em arquivo comum, na pasta dele, e a falha ao gravar não muda a decisão do hook. É um comportamento só, dentro do tamanho por item. Os dois achados não pedem commit novo neste PR.

afrouxamento real: não. A gravação ficou mais restrita, e nenhuma recusa, regra ou asserção saiu. O que muda para menos é a linha do registro quando a pasta ou o arquivo não são comuns: ela deixa de ser gravada, e o código de saída do hook segue o mesmo. O registro informa e não decide.

- ci: 54d1e41e4320f3853ad036b1a7be0d3e0b3376b8 verde

Run 52643044654: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes. Pendentes só os checks que esperam o parecer e o rótulo.

### Todo descritor aberto se fecha?
Sim. Cada descritor entra na lista logo depois de aberto, e o `finally` fecha todos. Uma sonda contou os descritores do processo antes e depois da chamada em nove casos (arquivo novo, cheio, por link, com outro nome, FIFO, pasta no lugar do arquivo, pasta por link, sem a pasta e sem a pasta de cima): a conta foi igual nos nove.

### A função serve aos outros registros sem mudar?
Em parte. O nome do arquivo e a linha vêm de fora, e nada nela é próprio do `erros.log`. Falta o modo de criação (A1), que os registros do hook `agentes` pedem mais fechado. Os registros que não giram pelo tamanho passariam a girar, o que seria decisão de cada um. Nenhum deles faz parte deste PR.

### A isenta da spec está coberta?
Sim. A condição antiga tinha duas partes, e as duas têm mutante em `tests/mutantes/v052-erros-log-sem-link.json`, com a spec verde no CI:

| Parte da condição antiga | Guarda nova | Teste que derruba o mutante |
|---|---|---|
| o registro existe | `except FileNotFoundError` (`:2606`) | `test_pasta_nova` |
| passou do limite | comparação com `LIMITE_LOG` (`:2604`), sem trocar nunca | `test_troca_pelo_tamanho` |
| passou do limite | a mesma comparação, no valor exato | `test_no_limite_exato_nao_troca` |

### O que foi conferido
- `tests/test_erros_log_arquivo_comum.py` no head: 13 testes verdes aqui. A suíte e a mutação são as do CI.
- O hook não espera: a abertura não bloqueia, e o registro continua sob o `except` de `registrar_erro`.
- A troca pelo tamanho mantém o limite e o nome do arquivo antigo.
- Fragmento em `changelog.d/` presente; o texto do PR diz o que não foi verificado e traz o critério de reversão.

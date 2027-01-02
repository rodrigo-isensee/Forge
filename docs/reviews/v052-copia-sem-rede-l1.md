---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-sem-rede-l1
commit: 4a036fde7ed1577b2e2ba38318a3afa43a2e27bf
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, corte L1 da cópia sem rede (PR 2090, E900.1741 e E900.1753)

## Sondas
- S1 · sem rede, pasta nova; `alheio` gravado no destino logo antes do `clone --shared` · espera: sai 1 e `alheio` fica · obtido: sai 1, `alheio` fica, e a saída diz "fica, com o que há nela"
- S2 · a mesma entrada, com a pasta vazia já existente antes do comando · espera: sai 1 e `alheio` fica · obtido: sai 1 e `alheio` fica
- S3 · sem rede e sem ataque, com a pasta vazia já existente · espera: a cópia nasce da base · obtido: sai 0, com "sem rede" e a data da base na linha do `criei`
- S4 · cópia nascida sem rede: procurar o caminho da pasta aberta (`/fd/`) em todo o `.git`, fora dos packs · espera: nenhum · obtido: nenhum; o origin é a URL, e o `git status` está limpo

## Parecer
**Aprovado** (rodada 2, E900.1753). Revalidação por delta, por uma instância nova do papel: li `1caafe32e6cf438d841f2cdd9249d77163ae525b..4a036fde7ed1577b2e2ba38318a3afa43a2e27bf`, 13 arquivos e 5 commits. Nenhum achado novo.

- ci: 4a036fde7ed1577b2e2ba38318a3afa43a2e27bf verde

Aqui rodei só os módulos que o delta toca: 354 testes verdes, 1 pulado. Toda condição mudada em `bin/forge-copia` tem mutante declarado (`forge-mutante --cobertura`), e a mutação das specs do diff está verde no CI.

### Achados da rodada 1
| Achado | Situação | Prova |
|---|---|---|
| A1, bloqueante | resolvido | O clone local que falha passa por `desfazer(git_falhou=True)`, e a saída diz o que ficou (S1 e S2). Teste `test_arquivo_alheio_que_entra_antes_do_clone_local_fica`, com os mutantes M24 e M25 mortos no CI. |
| A2, bloqueante | resolvido | Mudou a mensagem, não o teste: `test_clone_que_falha_sai_1_antes_de_procurar_a_base` está igual e segue separando a falha do clone da falha da base. Parte 8/10 verde. |
| A3, bloqueante | resolvido | `test_forge_copia_local` entrou na lista esperada; a comparação segue exata. Parte 2/10 verde. |
| A4, recomendado | resolvido | Sem rede, o aviso diz "já existe na base de objetos (sem rede, não consultei o remoto)"; com rede, o texto é o de antes. Teste novo e mutante M30. |

### O resto do delta
- No modo sem rede, o git escreve pela pasta aberta (`pasta_aberta`), e o destino é conferido de novo depois do `switch`. Com a rede, `onde` é o próprio `real`: os comandos são os de antes.
- O destino que já era link antes do comando segue valendo com a rede e sai com 1 sem ela. É recusa a mais, só no modo novo, com teste e mutante (M27).
- Depois que o clone local dá certo, a falha seguinte ainda apaga o conteúdo da pasta, como a rodada 1 aceitou e como já ocorre com a rede.
- O corpo do PR já diz que há um intervalo entre a conferência de vazia e o clone.

### As sete specs antigas de mutante
Todas seguem provando o mesmo ramo, sem afrouxar. Os testes citados e o `id` não mudaram, e as sete estão verdes na mutação do CI.

| Spec | Mutante | O que mudou |
|---|---|---|
| `v048-forge-copia-origem-3` | M18 | só `real` por `onde` no trecho procurado |
| `v0481-copia-base-fechada` | M1 | idem; o mutante ainda troca o commit pela árvore |
| `v0481-copia-base` | M4 | `real` por `onde` dos dois lados |
| `v0481-copia-mensagem` | M6 | o trecho ganhou `lugar`; o mutante ainda troca o `a.revisao` por `False` |
| `v049-copia-branch-padrao` | M1 e M6 | `real` por `onde` |
| `v052-copia-criacao-desfaz-2` | CD30 | o `desfazer` mudou de linha; o mutante ainda o tira |
| `v052-copia-liga-hooks` | M4 e M5 | `copia` por `aberta`, e o parâmetro novo na chamada |

Nos mutantes que ainda citam `real`, os testes rodam com a rede, onde `onde` e `real` são o mesmo caminho: só a guarda muda.

### A frase do desenho
A frase proposta descreve o código, com três precisões: a pasta pode já existir vazia; quem não apaga é a ferramenta, e só quando o clone local falha; e a troca do destino não mexe na pasta que entrou no lugar. Redação para o `software-architect` gravar, no lugar de "`lexists(real)` sai 1 sem apagar":

> o destino só serve se ainda é a pasta que o comando criou, ou abriu já vazia, e travou (mesmo inode, sem link no fim do caminho), e se segue vazia; senão, sai 1 sem apagar o que há nela. Entre essa conferência e o clone local há um intervalo curto. Por isso o git escreve pela pasta aberta, nunca pelo nome; se o clone local falha, a ferramenta não apaga o que ficou na pasta; e o destino é conferido de novo depois do `switch`: se mudou, sai 1 sem escrever nem apagar na pasta que entrou no lugar. Se o clone local deu certo e um passo seguinte falha, o conteúdo da pasta é apagado.

No mesmo documento, o `clone_local(base, real, url)` virou `pasta_aberta` e `conferir_local`, e o comando local termina em `-- <base> .`, rodado na pasta aberta, não em `<real>`.

### Tamanho e regra
- Código do PR inteiro: 85 linhas acrescentadas e 20 retiradas em `bin/`, dentro do teto de 150.
- afrouxamento real: não. O delta não toca em `docs/regras/`, `tests/config.json` nem hooks; nenhuma recusa sai, e a que entra é mais estrita.

## Rodada 1 (E900.1741): reprovado em 1caafe32e6cf438d841f2cdd9249d77163ae525b
Texto da rodada, sem mudança além do nível dos títulos.

### Achados (rodada 1)
- A1 (bloqueante) bin/forge-copia:3409 · reproduzido (S1): arquivo de outro processo que entra na pasta depois da conferência de vazia e antes do clone local é apagado. O git recusa a pasta ocupada (rc 128) e o `desfazer()` apaga o conteúdo; no clone pela rede o arquivo fica (S2).
- A2 (bloqueante) bin/forge-copia:3397 · reproduzido e vermelho no CI (parte 8/10): a mensagem nova traz "não criei" e derruba `test_forge_copia.Cria.test_clone_que_falha_sai_1_antes_de_procurar_a_base`, que exige a ausência desse texto.
- A3 (bloqueante) tests/test_testes_tocados.py:97 · reproduzido e vermelho no CI (parte 2/10): o mapa do `bin/forge-testes` ganhou `test_forge_copia_local`, e a lista esperada de `bin/forge-copia` neste teste não.
- A4 (recomendado) bin/forge-copia:536 · sem rede, a saída ainda diz "a branch já existe no remoto; parto do head dela", mas a ref é a da base, e o fetch dela (linha 3274) não tira a branch apagada no origin. No modo local, dizer que a ref é a da base.

### Sondas (rodada 1)
- S1 · sem rede, base conferida; `alheio` gravado no destino logo antes do `clone --shared` · espera: sai 1 e `alheio` fica · obtido: sai 1, "apaguei a cópia", `alheio` e a pasta apagados (na pasta vazia que já existia, `alheio` também some)
- S2 · com rede, `alheio` gravado no destino logo antes do clone pela rede · espera: sai 1 e `alheio` fica · obtido: sai 1 e `alheio` fica

### Parecer (rodada 1)
**Reprovado**, por três bloqueantes de correção pequena. O caminho principal segue o desenho (`docs/arquitetura/copia-sem-rede.md`, R0 com M3).

O que confere, por leitura e pelo `tests.test_forge_copia_local` (20 testes verdes aqui):
- A rede vem primeiro; a base só entra quando o clone pela rede falha. Com a rede, o comando do clone e a linha do `criei` são os de antes.
- A fonte é só a `base_conferida`, com ambiente positivo e o protocolo `file` numa única chamada. Commit e refs plantados no principal não chegam à cópia.
- O origin volta à URL, lida de volta; a config da cópia fica na lista permitida, e o alternates tem uma linha, a da base.
- `--revisao`, `--d2`, base ausente e conferência reprovada saem com 1, com o motivo e sem pasta. A pasta vazia que já existia antes do comando fica, porque não é dele.

#### A1: como corrigir
No rc diferente de 0 do clone local, o git já limpou o que ele mesmo criou; o que está na pasta pode ser de outro. Esse ramo precisa do mesmo cuidado do clone pela rede (`desfazer(git_falhou=True)`). A falha da conferência, depois de um clone com rc 0, segue apagando o conteúdo. Para o git morto no teto (rc 124), que não limpa, diga na saída o que ficou. Entra com o teste da S1 e o mutante do ramo.

#### As duas diferenças que o autor apontou
1. **Origin fora do GitHub, sem rede, sai com 1: respeita o desenho, que não precisa mudar.** A classe `url` do critério de parada já proíbe o modo local fora de `https://github.com/<dono>/<repo>`, e a base desses origins recebe as refs do principal, que o R0 exclui. Atendê-los seria outra decisão, do arquiteto com a segurança.
2. **Pasta criada e travada pelo comando, reusada se vazia: respeita a intenção do desenho, mas o texto dele precisa mudar.** O desenho manda sair com 1 se o destino existe depois da falha (`lexists(real)`). Hoje a ferramenta cria a pasta antes do clone, e a regra literal recusaria sempre. A troca por "mesmo inode e vazia" protege o que a regra protegia, desde que a A1 seja corrigida: ainda há um intervalo entre a conferência e o clone, ao contrário do que diz o corpo do PR. O ajuste do texto é do `software-architect`.

#### Tamanho e regra
- Código: 63 linhas acrescentadas e 7 retiradas em `bin/`, dentro do teto de 150.
- afrouxamento real: não. O diff não toca em `docs/regras/`, `tests/config.json` nem hooks; nenhuma recusa existente sai, e o modo novo só vale depois da falha da rede, com a base já conferida.

#### CI
No `commit:`, as partes 2/10 e 8/10 da suíte estão vermelhas (A2 e A3), e a `bateria` cai por elas. As duas specs de mutação do diff passaram.

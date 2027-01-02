---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-quadro-modulo-movimento
commit: 2fb582cfffe1769479cc91ad157c23554831e6a9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: o `movimento` do quadro muda de arquivo (v052, PR 2108)

- ci: 2fb582cfffe1769479cc91ad157c23554831e6a9 verde

afrouxamento real: não · o corpo do comando é o mesmo (árvore sintática igual à da base, tirado o prefixo `fc.`), nenhuma recusa nem asserção sai, as 6 isentas apontam condições que seguem sob mutante no módulo, e o módulo novo está sob o prefixo protegido `bin/forge_check_`

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| base e head dão a mesma saída, o mesmo código e os mesmos arquivos | comparação lado a lado, 209 chamadas em 17 estados do quadro | coluna inexistente, cartão ausente, um inválido entre dois, link, arquivo ilegível | passou, com a ressalva abaixo |
| o comando só mudou de lugar | árvore sintática de `cmd_movimento` na base e no módulo; nomes livres do módulo e atributos `fc.` conferidos contra o `forge-check` | nome que faltaria no módulo | passou |
| cópia sem o módulo recusa e nada grava | `test_copia_sem_o_modulo_do_quadro_sai_com_2_e_nada_grava` | módulo ausente | passou |
| os testes do item passam | 196 testes | n/a | passou |
| os 13 mutantes novos e os 22 repontados morrem | registro dos jobs `mutação (specs do diff)` do CI | cada condição movida | passou |

## Cenários e resultado real

### Comparação lado a lado
Base `eac75e14aaf82d176dc64206c99c7d40d9527dec` contra o head, pela linha de comando, cada lado em pasta própria vazia. Comparados código de saída, stdout, stderr e a árvore do projeto fictício (caminho, conteúdo, link e modo dos arquivos), com hora e caminho normalizados.

205 das 209 chamadas saíram iguais, entre elas: um e vários cartões, `--topo`, coluna inexistente na origem e no destino, cartão ausente sozinho e entre vários, cartão novo, atributos acima do teto, caractere de controle, entrada em Bloqueado, ID repetido, quadro e histórico por link, quadro sem ser UTF-8 e quadro ausente.

Ressalva: nas outras 4 (histórico que é uma pasta), o código de saída, o stdout, a última linha do erro e os arquivos são iguais; só o traceback muda de arquivo e de linha.

### Testes
- `python3 -m unittest -q tests.test_sobreposicao_quadro tests.test_forge_erros tests.test_forge_mutante.ConferirTodas tests.test_forge.SaidaSanitizada`: 196 testes, OK.
- `bin/forge-mutante --cobertura --base eac75e14aaf82d176dc64206c99c7d40d9527dec`: rc=0.

### Mutação (CI deste head, merge na base `eac75e14`)
Nenhuma mutação rodou nesta máquina. Nos 8 jobs `mutação (specs do diff)`: 64 mutantes `morreu`, nenhum sobrevivente nem sem veredito. Deles, 35 apontam para `bin/forge_check_quadro.py`: 13 novos e 22 que mudaram de arquivo. Nas 7 specs antigas os ids são os mesmos, e o trecho só ganha o prefixo `fc.`.

```
spec: tests/mutantes/v052-quadro-modulo-movimento.json
M1 · morreu · bin/forge_check_quadro.py:24
M2 · morreu · bin/forge_check_quadro.py:24
M3 · morreu · bin/forge_check_quadro.py:29
M4 · morreu · bin/forge_check_quadro.py:33
M5 · morreu · bin/forge_check_quadro.py:33
M6 · morreu · bin/forge_check_quadro.py:36
M7 · morreu · bin/forge_check_quadro.py:39
M8 · morreu · bin/forge_check_quadro.py:39
M9 · morreu · bin/forge_check_quadro.py:41
M10 · morreu · bin/forge_check_quadro.py:41
M11 · morreu · bin/forge_check_quadro.py:48
M12 · morreu · bin/forge_check_quadro.py:48
M13 · morreu · bin/forge_check_quadro.py:58
```

### Vermelho
`bin/forge-testes --vermelho eac75e14aaf82d176dc64206c99c7d40d9527dec --modulos test_sobreposicao_quadro`, rc=0, resumo:

```
vermelho: base=eac75e14aaf8 head=2fb582cfffe1 módulos=test_sobreposicao_quadro (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_check_quadro.py, changelog.d/v052-quadro-modulo-movimento.md, docs/indice-forge.md
tests.test_sobreposicao_quadro.MovimentoVarios.test_copia_sem_o_modulo_do_quadro_sai_com_2_e_nada_grava · H=ok · B=falha · prova (asserção)
```

Os demais testes do módulo passam na base, como se espera de uma mudança de lugar; o teste novo da linha antes da primeira seção é um deles, e a prova dele é a mutação.

Permissões e acessibilidade: n/a (linha de comando, sem tela; a rodada local foi como root, e o CI roda sem root).

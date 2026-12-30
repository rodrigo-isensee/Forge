---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, a parada da ferramenta de cópias (E900.1315, volta 1 do PR 2030)

Aprovado. O que reprovou o head `a8834277e5deea6c848bbdce70334a1ece29bf57` fechou: o teste do neto do hook agora cai sem a guarda e passa com ela. Ficam dois achados recomendados, de severidade baixa, para cartão.

Uma checagem pedida para a etapa não passou por inteiro: com terminal, a parada encerra o comando da versão, mas não o que ele abriu (A4). Não bloqueia porque o limite está declarado no corpo do PR, é o mesmo do comando de instalação e só aparece se o comando da versão deixar um processo para trás. A correção, ensaiada, não soma linhas.

- ci: e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d verde

CI lido por `gh pr checks 2030`: 10 partes da suíte, as specs de mutação do diff e a catraca verdes; o único pendente é `bateria (suíte verde, falta parecer)`, que espera o parecer.

afrouxamento real: não. Nenhuma recusa nem conferência fica mais fraca: o desfazer remove menos pasta que não é dele, e a parada alcança mais do que abriu. Risco: entre a conferência da pasta de cima e a remoção resta um instante, que só alcança pasta vazia.

## Achados
- A3 (recomendado) bin/forge-copia:401 · limpar parado no meio da busca no remoto sai pelo sinal sem mensagem. Já vinha do parecer anterior e segue fora deste PR, nas ideias.
- A4 (recomendado) bin/forge-copia:735 · com terminal, TERM, HUP ou Ctrl-C na parada deixam vivo o neto do comando da versão até a sessão do terminal acabar. Trocar `encerravel()` por `encerravel(True)` resolve sem somar linha.

## Passos do A4
1. Em repositório descartável, comando de versão do modelo de dependências igual a `sh -c "sleep 300 & echo $! > <arquivo>; wait"`.
2. `forge-copia clone ... --instalar` num terminal, com um shell vivo à frente; parar com TERM ou HUP só na ferramenta, ou com Ctrl-C.
3. Esperado: o `sleep` encerrado. Obtido nos três: a ferramenta sai pelo sinal, a pasta de cópias fica vazia e o `sleep` segue vivo; morre quando o terminal fecha.
4. Com `encerravel(True)` em cópia descartável: o `sleep` morre nos três, e os 2 testes da classe `Espera` passam.

O Ctrl-C não está no texto do limite declarado, que fala só de TERM e HUP. Severidade: baixa. Dono: `tech-lead`.

## O que mudou desde o parecer anterior
| Item | Conferência | Resultado |
|---|---|---|
| A1: teste do neto do hook | 5 rodadas com a guarda de `bin/forge-copia:612` e 5 sem ela | com: 5 passam; sem: 5 caem (o neto vivo e o destino recriado) |
| A2: teste instável | módulo inteiro 4 vezes, carga de 14 a 31; o teste que falhava, mais 26 vezes | sem falha |
| Comando da versão, sem terminal | TERM, HUP e INT só na ferramenta | neto encerrado, pasta de cópias vazia |
| Comando da versão, com terminal | TERM, HUP e Ctrl-C | neto vivo até o fim da sessão (A4) |
| Pasta de cima refeita por outro, ou trocada por link | teste novo, clone e worktree; rodado sem a guarda | passa com ela (fica) e cai sem ela |
| Comando da versão fora da parada | teste novo rodado sem a guarda | cai |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: TERM e INT na busca no remoto, sem processo vivo | classe `Limpeza` | origin que nunca responde | passou (A3) |
| CA-2: TERM e INT no clone e na worktree, sem cópia pela metade | `Espera` e `SobrasDaCriacao` | momento do sinal | passou |
| CA-3: parada no hook, inclusive com neto que ignora o pedido | classe `Limpeza` | sessão própria | passou |
| CA-4: parada na instalação, na versão e na espera de dependências | `Espera` | comando em curso | passou sem terminal; A4 com terminal |
| CA-5: o neto do hook não recria o destino | `test_com_terminal_o_neto_do_hook_nao_recria_o_destino` | shell vivo à frente | passou |
| CA-6: o desfazer não apaga o que não criou | `test_a_pasta_de_cima_que_outro_refez_fica` e o das pastas que já existiam | pasta refeita, link | passou |
| CA-7: uso comum igual | suíte do CI | com e sem terminal | passou no CI |

## Testes, vermelho e mutação
`python3 -B -m unittest tests.test_copia_parada` no head: 22 testes, `OK`, repetido 4 vezes.

Carga pelo `cpu.stat` do cgroup (não há `cpu.pressure`), das 19:14 ao fim das rodadas: usage_usec de 778344190997 a 780736038946; throttled_usec de 974220962092 a 978034208878.

Mutação: a do CI, verde em todas as specs do diff. `bin/forge-mutante --cobertura` sobre `a8834277e5de` e sobre `a29105be75a0` não lista condição sem mutante. Aqui, rodadas à mão em cópia descartável, sem cada uma das três guardas (hook, pasta de cima e comando da versão): os três testes caem.

Os dois que passam na base são esperados: a base não removia pasta de cima (o teste prova contra o head anterior, sem a guarda), e o outro confere o ajudante de teste.

```
vermelho: base=a29105be75a0 head=e7aebb99b93e módulos=test_copia_parada (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-parada.md, docs/qa/v052-copia-parada.md, docs/reviews/v052-copia-parada.md, docs/security/v052-copia-parada.md
tests.test_copia_parada.SobrasDaCriacao.test_com_terminal_o_neto_do_hook_nao_recria_o_destino · H=ok · B=falha · prova (asserção)
tests.test_copia_parada.Espera.test_o_neto_do_comando_da_versao_tambem_para · H=ok · B=falha · prova (asserção)
tests.test_copia_parada.SobrasDaCriacao.test_a_pasta_de_cima_que_outro_refez_fica · H=ok · B=ok · não prova (passa na base)
tests.test_copia_parada.Tabela.test_o_processo_de_outro_espaco_nao_conta · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (API ausente)=2; prova (asserção)=16; prova (exceção)=2
```

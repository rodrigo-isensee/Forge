---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-anotar-historico-sem-decisao
commit: 1b0f68bddd32f8da97d51b4d1fa45413ed903bec
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (o `anotar` recusa no Histórico o que seria lido como decisão do dono, PR 1716)

Etapa E1.3813, sobre a entrega da E1.3792. Diff lido contra a base 37001bbcf: 4 linhas em `bin/forge-check`, 1 em `bin/forge-testes`, o teste novo, a spec de mutação e o fragmento do changelog. Correção sem especificação nova: sem plano antecipado; sem tela, então acessibilidade não se aplica.

## Parecer
Aprovado, sem achado.

afrouxamento real: não. O diff só acrescenta uma recusa antes da gravação; nenhuma recusa anterior saiu nem mudou de código de saída, e o tipo `decisao` não muda. A catraca pede o rótulo porque `bin/forge-check` é arquivo protegido.

- ci: 1b0f68bddd32f8da97d51b4d1fa45413ed903bec verde
Check-runs do sha lidos na API: as dez partes da suíte, instalação, verificações longas, teto de pulados, mutação da spec, `bateria` e `catraca` com sucesso; os demais pulados (jobs de push na develop e cobertura informativa).

## Alguma linha legítima passa a ser recusada?
Não, fora o caso esperado: texto que **começa** pela frase da decisão, que os leitores já contam como decisão.

Sonda num pedido de mentira em pasta temporária; o registro real foi só lido. Cada linha do `## Histórico` voltou a passar pelo `cmd_anotar` do head, sem o carimbo antigo.

| Conjunto | Linhas | Entram | Recusa nova | Recusa anterior (linha que só a ferramenta grava) | Outra recusa anterior |
|---|---|---|---|---|---|
| Pedido v049 | 6140 | 1565 | 6 | 4569 | 0 |
| Todos os pedidos (inclui o v049) | 29000 | 14384 | 667 | 13945 | 4 |

- As 6 do v049 são registros de decisão escritos no Histórico (linhas 1963, 1965, 2595, 2746, 4620 e 4625 do arquivo); os leitores já as contam hoje. Nenhuma é andamento comum.
- Nos demais pedidos vale o mesmo: das 667 recusadas, as 667 já são contadas como decisão hoje.
- Nenhuma linha aceita foi lida como decisão pelos leitores do `forge-check`, do `forge_dono` e do hook de conformidade.
- Entram (saída 0): parecer conferido, acionamento, entrega, delegação ou relato que cita a decisão no meio da frase, decisão técnica do time, base do delta e patch do dono.
- Passa a ser recusado um relato que abre pela frase (por exemplo, "... pendente sobre o teto" ou "... de 21/12 cumprida"). É o comportamento certo, porque o leitor do `forge-check` o conta como decisão, e a saída é pôr um texto antes da frase.

## A mensagem diz como registrar do jeito certo?
Sim. Ela aponta `--tipo decisao --confere <critério> --literal "<fala do dono>"` e, para só citar, manda pôr um texto antes da frase. Os dois caminhos foram seguidos na sonda e gravaram. A mensagem não lista os valores de `--confere`; quem erra o valor recebe a lista na recusa seguinte.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3792: o histórico recusa o texto lido como decisão | `FormasLidasComoDecisao` (frase com e sem data, com ênfase, com espaço estranho antes, data colada, sem o `forge_dono`) | começo da linha, nos dois leitores | passou |
| E1.3792: a recusa não grava e diz o caminho | `test_a_mensagem_diz_como_gravar_a_decisao`; `Base.recusa` confere o arquivo intacto e a saída 2 | nada gravado | passou |
| Andamento comum segue entrando | `OQueSegueEntrando` e a sonda das linhas reais | citação no meio, linha da ferramenta | passou |
| Métrica: formas do histórico lidas como decisão = 0 | sonda das linhas reais | 14384 aceitas | 0 |
| Um comportamento, até 150 linhas | diff | 5 linhas fora testes e documentação | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_anotar_historico_sem_decisao tests.test_anotar tests.test_decisao_a_mao_recusada`: `Ran 50 tests`, `OK`.
- Vermelho antes do verde, `bin/forge-testes --vermelho 37001bbcfeae30818a0a699e615d3e06896f7dd0 --modulos test_anotar_historico_sem_decisao`:

```
vermelho: base=37001bbcfeae head=1b0f68bddd32 módulos=test_anotar_historico_sem_decisao (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-anotar-historico-sem-decisao.md
contagem: não prova (passa na base)=6; prova (asserção)=9
```

Os 9 que provam são os de `FormasLidasComoDecisao`; os 6 que passam na base são os de `OQueSegueEntrando`, que guardam o que não podia mudar.

- Cobertura, `bin/forge-mutante --cobertura --base 37001bbcfeae30818a0a699e615d3e06896f7dd0`: as duas linhas de guarda mudadas (`bin/forge-check:7200` e `:7201`) saem `coberta`.
- Mutantes: a rodada local **não rodou** (três tentativas, `CPU estrangulada no cgroup. Nada foi executado`). Vale a do CI no mesmo head (run 51570025748, job 159397169922, `rev` 4532719b9 = junção de 37001bbcf com 1b0f68bdd), com os ids trocados pela guarda:

```
base=37001bbcfeae30818a0a699e615d3e06896f7dd0 mb=37001bbcfeae30818a0a699e615d3e06896f7dd0 rev=4532719b975e98fc39b00d5db26656f80fa01e64
morreu · bin/forge-check:7201
morreu · bin/forge-check:7200
morreu · bin/forge-check:7201
morreu · bin/forge-check:7200 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
morreu · bin/forge-check:7203
morreu · bin/forge-check:7201 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
```

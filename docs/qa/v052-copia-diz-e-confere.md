---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-diz-e-confere
commit: d952211a9d4265bfb38da2b9ff9be78cc38f603a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052 E900.971 (PR 1990, cinco consertos da ferramenta de cópias)

- ci: d952211a9d4265bfb38da2b9ff9be78cc38f603a verde

No `gh pr checks 1990` do `commit:`, tudo passou ou foi pulado; só `bateria (espera parecer)` estava pendente, à espera do parecer. A suíte e a mutação (as 5 specs do diff, incluídas as duas novas) são as desse run; nenhum mutante rodou nesta máquina.

afrouxamento real: nenhum. A ajuda do `--enviadas` mudou só no texto; o nome de cópia ganhou só um aviso; a conferência da base recusa mais casos. A única retenção maior é a da espera completa com marca anterior: ela recomeça o prazo de 7 dias uma vez, e continua passando pela mesma conferência para ser promovida. Nenhum valor esperado de teste antigo mudou.

## Plano
Base `2f3d3289cb98e86fbebd967fcffc38f9522e83d3` (develop) e head, extraídos lado a lado em pasta descartável, com repositório, pasta de casa, pasta de estado, base de objetos e `gh` fictícios. As mesmas sondas rodaram nas duas árvores e as saídas foram comparadas. Os critérios são os consertos 1 a 5 da lista do cartão.

- Caminho feliz: nome de cópia válido, base íntegra sem escrita, espera boa que promove.
- Bordas: nome já tomado, sufixos, branch com várias barras, destino por link, quebra de linha no nome, `--papel` vazio e inválido, repositório com o git em outra pasta, pasta que não se lista, marca antiga ou estranha, prazo de 1 h e de 7 dias.
- Erros e permissões: erro de sistema passageiro e repetido, conteúdo inválido, permissão real sem o privilégio do root.
- Acessibilidade: não se aplica (ferramenta de linha de comando).

## Critério → teste → resultado
Os testes são de `tests/test_copia_diz_e_confere.py`; as sondas são as do QA.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1. A ajuda do `--enviadas` diz o que o modo faz | `Ajuda`; `varrer` em ensaio nos dois modos | critério trocado, não somado | passou |
| 2. Aviso do nome na criação, com nome que o hook aceita; a cópia nasce igual | `NomeDaCopia`; sonda de nomes | exatamente quando o hook recusaria | passou |
| 3. A conferência da base usa o topo certo | `test_a_sombra_confere_a_base_pelo_topo_tambem_com_o_git_em_outra_pasta`; sonda | git em outra pasta | passou |
| 4. A conferência da base vale para tudo o que há dentro dela | `BaseConferida` (três testes de sandbox); sonda por nível | permissão | passou |
| 5. O tempo em escrita não conta no prazo da espera completa | `VistaDaEspera`; sonda de prazos | 1 h, 7 dias, uma vez só | passou |

## Cenários e resultado real

### Reprodução de cada item, develop e head
| Item | develop | head |
|---|---|---|
| 1 | ajuda promete "solta também"; cópia de branch mesclada e apagada sai no ensaio comum e fica no `--enviadas` | ajuda diz que o critério é outro; mesmo comportamento |
| 2 | nome fora do padrão é criado sem aviso e o hook recusa a escrita | avisa e sugere um nome que o hook aceita; `clone` e `worktree` |
| 3 | reproduzido pela chamada da função | recusa a base |
| 4 | reproduzido com permissão real | recusa em todos os casos da lista; a base íntegra continua valendo |
| 5 | espera completa sai no primeiro erro passageiro | fica, recomeça o prazo uma vez e promove depois |

### Mesma resposta fora dos casos consertados
- `varrer --seco` e `varrer --enviadas --seco` com sete cópias (limpa, suja, com stash, com commit não enviado, recente, destacada e mesclada com a branch apagada), com o item acabado e com o item aberto: saídas idênticas nas duas árvores.
- Criação de cópia: configuração local, arquivos, HEAD na origem e branch iguais; a diferença na saída é só a linha do aviso (e o sha dos commits fictícios, que varia por rodada).
- `deps --selar`: espera boa em ensaio e valendo, conteúdo inválido, espera em escrita nova e vencida, erro repetido e marca que é link, FIFO ou pasta: mesma resposta. Difere só nos dois casos do conserto 5.
- Os nomes sugeridos pelo aviso, para branches com e sem barra, criaram a cópia sem novo aviso e passaram no hook.

### Módulo do pedido
`python3 -B -m unittest tests.test_copia_diz_e_confere`: 13 testes, OK.

### Vermelho antes do verde
`bin/forge-testes --vermelho 2f3d3289cb98e86fbebd967fcffc38f9522e83d3 --modulos test_copia_diz_e_confere`:

```
vermelho: base=2f3d3289cb98 head=d952211a9d42 módulos=test_copia_diz_e_confere (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-diz-e-confere.md
contagem: não prova (passa na base)=3; prova (asserção)=10
```

Os três que passam na base guardam o que não podia mudar: base ausente dita como ausente, sem aviso fora do caso e prazo não renovado ao tirar o registro. A rodada foi como root (aviso da ferramenta); os testes de permissão tiram o privilégio no processo filho.

### Mutantes
`bin/forge-mutante --cobertura --base 2f3d3289cb98e86fbebd967fcffc38f9522e83d3`: rc=0, as sete linhas de condição mudadas de `bin/forge-copia` estão cobertas por mutante declarado. A prova de que morrem é a do CI: os jobs `mutação (specs do diff)` passaram no `commit:`.

## Carga
Sem teste de velocidade nem E2E. A máquina estava carregada (carga acima de 60 no começo); rodou um módulo por vez.

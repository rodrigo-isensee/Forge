---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-aviso-de-submodulo
commit: 4fd333bb60efcf7d3d8ef6ad51ac841d3774fad2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, o `forge atualizar` mostra o aviso de submódulo em outro commit (PR 1787, E900.355)

Aprovado. O aviso que o `forge-upgrade` emite passa a aparecer uma vez, com um submódulo, com dois e com o doutor achando problema novo, e não aparece sem submódulo nem com o submódulo em dia. Há um caso em que o submódulo termina atrasado e nada avisa (A1): é anterior a esta entrega e vai para cartão.

afrouxamento real: não (contra a develop: o diff só acrescenta a impressão de uma linha que antes ficava escondida; nenhuma recusa, conferência, pergunta ou código de saída muda, e `tests/config.json` não é tocado)

- ci: 4fd333bb60efcf7d3d8ef6ad51ac841d3774fad2 verde
Lido por `gh pr checks 1787` com a rodada do head de código terminada: suíte 10/10, instalação, catraca e `mutação (specs do diff)` verdes.

## Achados

- A1 (recomendado) bin/forge-atualizar:522 · develop local divergida e commit novo do submódulo na do remoto: a mesclagem posterior traz o commit, a pasta fica no antigo e o atualizar termina Pronto sem aviso (reproduzido em sonda). Anterior a esta entrega; vira cartão.

## Critério → teste → resultado

A entrega não tem especificação com `CA-n`; o critério é o da etapa E900.329 e o das perguntas do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Um submódulo em outro commit: aviso uma vez, com o nome | `test_submodulo_em_outro_commit_mostra_o_aviso_com_o_nome` | um | passou |
| Problema novo do doutor: aviso e achado aparecem | `test_problema_novo_do_doutor_mostra_o_aviso_e_o_achado` | fim com falha (saída 1) | passou |
| Sem submódulo: sem aviso, resto da saída escondido | `test_sem_submodulo_nao_mostra_aviso` | vazio | passou |
| Dois submódulos atrasados: uma linha com os dois nomes | sonda | mais de um | passou |
| Dois submódulos, um atrasado: só o nome dele | sonda | seleção | passou |
| Submódulo no commit registrado: sem aviso | sonda | em dia | passou |
| Nome com espaço e acento: aviso com o nome legível | sonda | caracteres especiais | passou |
| Commit do submódulo trazido pela mesclagem posterior | sonda | develop divergida | sem aviso (A1) |

## Cenários e resultado real

- Sondas: 6 casos em repositórios de brinquedo no rascunho, com o `claude` falso de `tests/test_atualizar.py`; nada tocou instalação de verdade.
- Vermelho antes do verde (`bin/forge-testes --vermelho a26993d0d7ce95355806e8f33081747d33277dbf --modulos test_atualizar_aviso_de_submodulo`):

```
vermelho: base=a26993d0d7ce head=4fd333bb60ef módulos=test_atualizar_aviso_de_submodulo (restrito por --modulos)
revertidos à base: bin/forge-atualizar, changelog.d/v052-atualizar-aviso-de-submodulo.md
mantidos no HEAD: tests/mutantes/v052-atualizar-aviso-de-submodulo.json, tests/test_atualizar_aviso_de_submodulo.py
tests.test_atualizar_aviso_de_submodulo.AvisoDoSubmodulo.test_problema_novo_do_doutor_mostra_o_aviso_e_o_achado · H=ok · B=falha · prova (asserção)
tests.test_atualizar_aviso_de_submodulo.AvisoDoSubmodulo.test_sem_submodulo_nao_mostra_aviso · H=ok · B=ok · não prova (passa na base)
tests.test_atualizar_aviso_de_submodulo.AvisoDoSubmodulo.test_submodulo_em_outro_commit_mostra_o_aviso_com_o_nome · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=2
```

O caso sem submódulo passar na base é o esperado: ele guarda o que não deve mudar.

## Mutantes

`tests/mutantes/v052-atualizar-aviso-de-submodulo.json` cobre o que o diff muda:

| Guarda em `bin/forge-atualizar` | Mutante da spec |
|---|---|
| a linha do aviso vai para a tela | troca a impressão por nada |
| só a linha do aviso passa (única condição nova, linha 522) | troca o filtro por verdadeiro |
| o aviso sai também quando o doutor acha problema novo | condiciona a impressão ao doutor sem achado |

`bin/forge-mutante --cobertura --base a26993d0d7ce95355806e8f33081747d33277dbf` (sem o identificador do mutante):

```
coberta · bin/forge-atualizar:522 · tests/mutantes/v052-atualizar-aviso-de-submodulo.json · declarado, não provado
```

A rodada dos mutantes é a do CI: check `mutação (specs do diff)` verde neste head (run 51864792535). Não foi repetida à mão.

## Acessibilidade e permissões

Saída de terminal em texto, sem tela. Nenhuma permissão muda.

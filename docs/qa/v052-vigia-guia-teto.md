---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-guia-teto
commit: 93953f7d0989121c43267736add3e0e240617552
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, E900.217 (PR 1769, parecer da E900.240)

Aprovado, com um achado recomendado. No PR sem check nenhum, o vigia imprime a linha e o código que o guia passou a dizer, na 20.ª leitura, e o guia diz o que conferir. O laço à mão não mudou.

- ci: 93953f7d0989121c43267736add3e0e240617552 verde

## Achados

- A1 (recomendado) tests/test_vigia_guia.py:49 · O teste prende "20 leituras" da linha de erro, mas não o "20.ª leitura" da frase anterior do guia. Com o ordinal trocado, ou o teto mudado e só a linha citada atualizada, o teste passa. Conferir o ordinal pelo mesmo número.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O guia diz a saída do PR sem check, com o número do script | `test_guia_diz_a_saida_sem_check_e_o_proximo_passo` e sonda | 20.ª leitura; teto 19 e 21; código | passou, ver A1 |
| O guia diz o que fazer nela | o mesmo teste | os dois comandos de conferência | passou |
| O guia deixa de prometer espera sem teto no PR sem check | `test_guia_nao_promete_espera_sem_teto_no_pr_sem_check` | frase antiga | passou |
| O laço à mão segue igual | comparação da seção entre base e head; `tests.test_esperar_estado` | `n/a` | passou |

## Perguntas do brief
1. **Quem segue o guia num PR sem check sabe o que fazer?** Sim. A linha impressa é a do guia, e ele manda conferir o conflito e o workflow, corrigir e lançar o vigia de novo. Os dois comandos são a forma usual do `gh`.
2. **O teste cai se o número ou a frase mudar?** Na linha de erro e no código, sim, no script e no guia. No ordinal "20.ª leitura" do guia, não (A1).
3. **O laço à mão segue igual?** Sim. A seção "O laço do PR sem teto, à mão" tem o mesmo sha256 na base e no head (`4dcd2df20271`).
4. **O teste passa repetido e sem rede?** Sim. 30 rodadas no mesmo processo (60 testes, 0 falhas), com conexão de rede, resolução de nome, subprocesso e espera real proibidos: nenhuma tentativa.

**afrouxamento real: não.** Comparado com a develop, mudam o texto do guia, um teste novo, uma lista de mutantes e o fragmento. Nenhum script, limite, check ou teste existente muda.

## Cenários e resultado real
Vigia do head com um `gh` falso, fora do repositório, `--intervalo 0`.

| Caso | Saída | Código | Leituras |
|---|---|---|---|
| Nenhum check, PR mesclável | `fim=erro: nenhum check depois de 20 leituras` | 2 | 20 |
| Nenhum check, `mergeable` ainda desconhecido | a mesma | 2 | 20 |
| Só o status de espera, com um exigido | a mesma | 2 | 20 |
| Nenhum check, PR em conflito | `fim=conflito` | 1 | 1 |

Mutações numa cópia de brinquedo, com `tests.test_vigia_guia`:

| Mudança | O teste |
|---|---|
| Sem mudança (controle) | passa |
| Script: teto 19 ou 21, outra frase, outro código | cai |
| Guia: 21 leituras, outra frase, outro código | cai |
| Guia: sem o comando de conflito ou o do workflow; de volta o "sem teto" | cai |
| Guia: só o ordinal trocado para 30.ª | passa (A1) |
| Script com teto 30 e só a linha citada atualizada no guia | passa (A1) |

- Testes que leem o guia: `python3 -m unittest tests.test_vigia_guia tests.test_esperar_estado tests.test_comandos_gh_dica`, 40 testes, `OK`.
- Vermelho (`bin/forge-testes --vermelho 4343ad22face75eb96cc872666d82a64d261addd --modulos test_vigia_guia`), saída 0:

```
vermelho: base=4343ad22face head=2f64b411b228 módulos=test_vigia_guia (restrito por --modulos)
revertidos à base: changelog.d/v052-vigia-guia-teto.md, docs/reviews/v052-vigia-guia-teto.md, skills/esperar-estado/envio-longo.md
mantidos no HEAD: tests/mutantes/v052-vigia-guia-teto.json, tests/test_vigia_guia.py
tests.test_vigia_guia.GuiaDoVigia.test_guia_diz_a_saida_sem_check_e_o_proximo_passo · H=ok · B=falha · prova (asserção)
tests.test_vigia_guia.GuiaDoVigia.test_guia_nao_promete_espera_sem_teto_no_pr_sem_check · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=2
```

- O `head` acima é o commit do parecer de review, que só acrescenta documento ao commit revisado.
- CI do commit revisado, check-runs de `93953f7d0` lidos pela API: todos `success` ou `skipped`, inclusive a suíte e a mutação das specs do diff. A mutação declarada não foi rodada aqui.
- Não é pedido de controle: o diff não muda código que decide.

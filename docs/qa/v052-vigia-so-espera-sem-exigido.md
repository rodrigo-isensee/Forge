---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-so-espera-sem-exigido
commit: 91ebec1f45831ecd208c103c0d990dc66de21721
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, E900.312 (PR 1780)

Aprovado. Num destino sem check exigido, o PR que só tem os status de espera saía `fim=verde` na base e agora sai com `fim=erro` e 2 na 20.ª leitura. Com check do CI ao lado, o fim vermelho, cancelado e são é o mesmo da base.

- ci: 91ebec1f45831ecd208c103c0d990dc66de21721 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só status de espera, sem exigido: nunca verde | `test_so_o_sinal_sem_exigido_nunca_e_verde` e sonda | cada status, os dois, pendente e success; 20.ª leitura | passou |
| Check são ao lado do sinal: verde na 1.ª | `test_sinal_sem_exigido_com_check_verde_ao_lado_e_verde` e sonda | check run e status de outro nome | passou |
| Vermelho ou cancelado ao lado do sinal | sonda | 1.ª leitura e depois de 25 leituras pendentes | passou |
| Nenhum check e sinal com exigido: erro | suíte do módulo e sonda | lista vazia; exigido ausente | passou |
| O sinal não conta para o teto, um check conta | sonda | 19 e 20 leituras só de sinal | passou |

## Perguntas do brief
1. **O fim que o vigia diz é o certo?** Sim, nos quatro grupos da tabela abaixo.
2. **Os mutantes declarados cobrem a guarda nova?** Sim. O diff muda uma condição, `bin/forge-vigiar-ci:231`. A spec `tests/mutantes/v052-vigia-so-espera-sem-exigido.json` cobre a volta à lista vazia, o descarte de todo status e um sinal qualquer segurando a espera, e tem um mutante a mais para o verde no teto. A spec `tests/mutantes/v048-vigiar-ci-3.json` foi atualizada para o texto novo e segue com o mesmo teste e a mesma guarda.

**afrouxamento real: não.** Comparado com a develop, só mudam rollups sem nenhum check do CI, que antes davam um fim na hora e agora esperam até o teto ou até o check aparecer. Nenhum exigido, recusa ou asserção sai.

## Cenários e resultado real
Sonda sem rede: o `main()` da base e o do head com as leituras do PR dadas em memória, destino sem exigido salvo onde dito.

| Caso | Base | Head |
|---|---|---|
| Só status de espera, pendentes ou em success | `fim=verde`, 0, na 1.ª | `fim=erro`, 2, na 20.ª |
| Só status de espera, com `bateria` exigido | `fim=erro`, 2, na 20.ª | igual |
| Nenhum check | `fim=erro`, 2, na 20.ª | igual |
| Sinal e check são | 0, na 1.ª | igual |
| Sinal e check vermelho | `fim=vermelho: testes`, 1 | igual |
| Sinal e check cancelado | `fim=vermelho: testes`, 1 | igual |
| Sinal e status externo vermelho | `fim=vermelho: lint`, 1 | igual |
| Sinal e check pulado | `fim=verde`, 0 | igual |
| Pendente 25 vezes, depois são | 0, na 26.ª | igual |
| Pendente 25 vezes, depois cancelado | 1, na 26.ª | igual |
| 19 só de sinal, depois são | 0, na 1.ª | 0, na 20.ª |
| 19 só de sinal, depois vermelho | 0, na 1.ª | 1, na 20.ª |
| 20 só de sinal, depois são | 0, na 1.ª | `fim=erro`, 2, na 20.ª |

- Vermelho antes do verde (`bin/forge-testes --vermelho b1176a7f22579c7e301151220ad962e7377037e6 --modulos test_vigiar_ci`), saída 0; das linhas por teste, só a que prova:

```
vermelho: base=b1176a7f2257 head=0a6d57846084 módulos=test_vigiar_ci (restrito por --modulos)
revertidos à base: bin/forge-vigiar-ci, changelog.d/v052-vigia-so-espera-sem-exigido.md, docs/reviews/v052-vigia-so-espera-sem-exigido.md
mantidos no HEAD: tests/mutantes/v048-vigiar-ci-3.json, tests/mutantes/v052-vigia-so-espera-sem-exigido.json, tests/test_vigiar_ci.py
tests.test_vigiar_ci.VigiarCi.test_so_o_sinal_sem_exigido_nunca_e_verde · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=59; prova (asserção)=1
```

- O head `0a6d57846084` da rodada acima difere do revisado só por um parecer de outro portão.
- `test_sinal_sem_exigido_com_check_verde_ao_lado_e_verde` passa também na base: guarda o que não podia mudar, e quem o faz cair são os mutantes da guarda.
- Cobertura (`bin/forge-mutante --cobertura --base b1176a7f22579c7e301151220ad962e7377037e6`): `bin/forge-vigiar-ci:231` sai `coberta`; nenhuma condição mudada sem mutante declarado.
- Mutantes: a rodada local foi recusada pelo semáforo da máquina (CPU estrangulada no cgroup, nada executado). A prova é a do CI no commit revisado: os jobs `mutação (specs do diff)` das duas specs saíram `success`.
- CI do commit revisado (run 51855845218): concluído em `success`, com a suíte nas 10 partes, a catraca e o teto de pulados verdes. A suíte inteira não foi rodada aqui.
- Acessibilidade e E2E: `n/a`, comando de terminal sem tela.

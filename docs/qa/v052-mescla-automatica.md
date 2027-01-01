---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-automatica
commit: fcad2563dfe1fa15ae632afb42af5afa87269e22
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-30
---
# QA: v052, junção automática na develop, volta 1 (E900.1354, PR 2034)

Aprovado no delta desde e47954c7: os três bloqueantes da volta anterior fecharam e nenhuma sonda juntou o que não devia nos casos pedidos, salvo o limite do A6.

- ci: fcad2563dfe1fa15ae632afb42af5afa87269e22 verde

`gh pr checks 2034` no head: as 10 partes da suíte, a mutação (7 specs do diff), a instalação e a catraca em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.

Os testes e as sondas rodaram em 4aba6741. O head revisado é o merge da develop 09edac6e sobre ele, sem conflito: o patch-id do diff contra a develop, fora das pastas de parecer, é o mesmo antes e depois (2675ce67). Os testes não foram refeitos.

afrouxamento real: sim, só com o botão ligado; desligada, como é entregue, nenhum controle fica mais fraco. Risco: ligada, a ferramenta junta sem um agente decidir, inclusive sobre base que andou sem arquivo em comum (CI do PR feito na base anterior), e o botão está ao alcance de quem usa a mesma máquina e conta.

## Achados
- A4 (recomendado) bin/forge-fechar:3543 · mantido da volta anterior (linhas fora do delta): merge feito e gh fora logo depois, o PR entra na develop sem linha no .log. Sugestão: registrar a junção como não confirmada antes de parar.
- A6 (recomendado) bin/forge-fechar:3184 · develop que fica vermelha no MESMO sha depois do 6b (nova execução do CI dela) não é relida: o disparo junta (reproduzido; o CI pós-merge sai com código 5). Sugestão: repetir o ci_antes_do_merge na releitura final.
- A7 (recomendado) bin/forge-fechar:2206 · PR de fork é filtrado no jq do laço e fica de fora sem mensagem (reproduzido com jq), enquanto o documento diz que o laço diz o motivo. Sugestão: listar o fork e passar por fora().

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 Desligada não junta | test_sem_o_arquivo..., test_outro_texto..., test_link..., test_botao_de_outro_usuario..., CT-12 | ausente, link, outro dono, conteúdo | passou |
| CA-2 Desligada diz como ligar | test_desligada_diz_como_ligar, test_desligado_o_laco... | mensagem | passou |
| CA-3 Ligada junta o elegível, um por vez | CT-13 | dois PRs | passou |
| CA-4 Uma linha por junção | test_a_juncao_grava_uma_linha..., CT-13 | queda do gh | passou no caminho normal; A4 na queda |
| CA-5 Cada recusa com mensagem | test_pr_que_fica_de_fora..., CT-14 | um motivo por vez | passou; A7 no fork |
| CA-6 O segundo é conferido contra a develop nova | CT-13, test_develop_que_anda... | arquivo em comum, develop vermelha | passou; limite em A6 |
| CA-7 Desligar no meio para a junção | test_desligar_no_meio_da_espera... | na espera | passou |
| CA-8 Ligar e desligar pelo corpo do PR | CT-11 | ligar | passou |
| CA-9 Parecer ou check que muda no último instante | CT-15, test_rodada_mais_nova..., test_parecer_devops... | releitura final | passou |

## Cenários e resultado real
Tudo com o `forge-fechar` de 4aba6741, `gh` e `forge-check` falsos, remoto e HOME de teste. O botão não foi criado no HOME real, nenhum `--disparo` rodou contra o GitHub.

- CT-11: corpo do PR lido: traz o comando de ligar e o `rm`.
- CT-12: botão como diretório, FIFO, CRLF, sem quebra de linha e link pendurado: código 1, nenhum merge, `para ligar: echo ligada > <arquivo>`.
- CT-13: laço com o item real e dois PRs elegíveis, CI da develop pendente nas primeiras leituras: o primeiro entra, o segundo vê `a base andou 3 commits sem conflito`, espera o CI da develop e entra no grupo seguinte; 2 merges, 2 linhas no `.log`, código 3 (limpeza pendente).
- CT-14: laço real com check vermelho, conflito, `docs/z` e branch sem pedido: quatro linhas `fica de fora` com o motivo, nenhum merge.
- CT-15: cada um dos três pareceres reprovado, catraca em failure, check-run extra cancelado, extra em fila e rodadas sumidas, todos só na última leitura: código 1, nenhum merge, motivo na tela.
- Sondas S1, S2 e S3 do review e a do devops (segurança): viraram testes, verdes.
- A1 da volta anterior: `bin/forge-testes` igual ao da base; `tests/test_plano_roda_o_teste_certo.py` 8 de 8.
- A6: `runs` da develop trocado para failure na releitura final: 1 merge, código 5.

## Provas
- `tests/test_fechar_disparo.py` inteiro, em lotes: 27 de 27 verdes. `test_fechar_laco`: os 2 testes dos trechos de mutante alterados, verdes.
- Vermelho antes do verde, à mão (o `forge-testes --vermelho` roda o módulo em série e não cabia no prazo):

```
vermelho: base=e47954c79f73 head=4aba6741b086 voltou=bin/forge-fechar
rc=1 Disparo.test_desligada_diz_como_ligar
rc=1 Disparo.test_link_para_um_arquivo_que_diz_ligada_conta_como_desligado
rc=1 Disparo.test_botao_de_outro_usuario_conta_como_desligado
rc=1 Disparo.test_parecer_devops_fora_de_aprovado_para
rc=1 Disparo.test_outro_texto_no_arquivo_tambem_desliga
rc=1 Disparo.test_parecer_devops_reprovado_depois_da_elegibilidade_para
rc=1 Disparo.test_rodada_mais_nova_sem_sucesso_no_instante_do_merge_para
rc=1 LacoDoDisparo.test_desligado_o_laco_nao_le_nada_e_sai_com_zero
rc=1 LacoDoDisparo.test_pr_que_fica_de_fora_diz_o_motivo_so_no_disparo
rc=1 Disparo.test_develop_que_anda_no_passo_4_em_arquivo_do_pr_para
rc=1 Disparo.test_develop_que_anda_vermelha_depois_do_6b_para
```

- Mutação: os 7 jobs `mutação (specs do diff)` de fcad2563 em `pass`. `bin/forge-mutante --cobertura --base e47954c7`: código 0; só uma linha de texto sem mutante, a declaração `local` de `bin/forge-fechar:3160`.

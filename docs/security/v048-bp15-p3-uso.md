---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p3-uso
commit: e1cc5b005a737b6d04e581878d8e77f485f50461
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1193, PR 1116, BP15 P3 eventos de uso, volta 1)

Gatilhos: dados-pessoais (telemetria de uso no modelo de projeto; `gatilhos_seguranca` do desenho BP15, P3).

## Escopo lido
Revalidação por delta: `forge-check parecer delta` de `9966198c..e1cc5b00`; no domínio, `templates/projeto/docs/devops/uso.md` e `skills/observabilidade-incidentes/SKILL.md`, relidos inteiros no head. Fora do domínio, mas conferido por ser a prova: `tests/test_modelo_uso.py` (rodado localmente: 8 testes, OK). A 1ª rodada fica no git (`bc045e90`).

- ci: e1cc5b005a737b6d04e581878d8e77f485f50461 verde

## Estado dos achados anteriores
- A1 (bloqueante): fechado. `uso.md:21` põe identificador de requisição, de rastreio e de correlação nos proibidos, com o motivo; `uso.md:28` manda o evento sair sem o id da requisição e sem a hora do envelope (só `dia`), ou num log próprio quando o logger não deixa tirar; `SKILL.md:20` repete a exceção à linha padrão de `SKILL.md:11`. Prova: `test_proibidos_contem_o_minimo`, `test_evento_sai_sem_id_de_requisicao_e_sem_hora`, `test_skill_aponta_para_o_modelo_sem_id_nem_hora`.
- A2 (recomendado): fechado. `uso.md:10`: nome fixo no código, nunca URL, rota com valor nem parâmetro. Prova: `test_funcao_e_nome_fixo_nunca_url_nem_rota`.
- A3 (recomendado): fechado. `uso.md:30`: sem ADR, o bruto sai na agregação diária ou na rotação do log, o que vier antes. Prova: `test_retencao_tem_padrao_sem_adr`.

## Outras formas de ligar o evento à pessoa (procuradas no delta)
- Ordem das linhas no log compartilhado: sem hora nem id, a linha `evento=uso` ainda fica ao lado da linha de acesso da mesma requisição, e a vizinha tem hora, IP ou usuário. Sem ganho para quem ataca: quem lê esse arquivo já tem, na linha de acesso, rota, hora, resultado e latência por IP ou usuário; o evento de uso não acrescenta campo novo sobre a pessoa. O que A1 pedia era o evento não virar dado pessoal por si, e isso vale; o bruto morre na agregação diária ou na rotação (`uso.md:30`), e o agregado não tem ordem. No log próprio, alinhar a sequência com o log de acesso pede o próprio log de acesso, com o mesmo resultado. Sem achado.
- Tamanho do lote: o modelo não prevê envio em lote nem coletor (`uso.md:29`, leitura local, sem serviço hospedado salvo ADR); não há lote por sessão para medir. Sem caminho.
- Contagem pequena por dia: o agregado diário com contagem 1 numa função rara só identifica alguém para quem já sabe, por fora, que a pessoa usou a função naquele dia, e ganha só `resultado` e faixa de `duracao`. O agregado é de leitura local, não publicado; sem caminho realista de ganho. Sem achado; se um projeto publicar o agregado, é a ADR de `uso.md:29` que pede o parecer (`uso.md:5`).
- `versao` com implantação gradual (canário para poucos usuários) poderia estreitar o grupo, mas continua dependente de saber por fora quem estava no canário e não revela conteúdo. Sem achado.

## Conclusão
Os três achados da 1ª rodada estão fechados com texto e teste. Nenhuma outra ligação realista entre o evento e a pessoa no delta. Aprovado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta e o teste novo rodado localmente; sem varredor de segredos nem SAST no PATH (lacuna do ambiente, sem impacto: só texto e teste estrutural).

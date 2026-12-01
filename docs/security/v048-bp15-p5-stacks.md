---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p5-stacks
commit: e59b6164a4dcd4fc2e654fa37ca1ea9abfcdd411
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, seção Entrega nas stacks (PR 1121, BP15 P5, 1.ª rodada, E14.1212)

Diff lido contra a develop (e0e251db..e59b6164): `stacks/node-react/pronto.md`, `stacks/python/pronto.md` (seção `## Entrega`), `tests/test_stacks_entrega.py` e o fragmento do changelog. Conferidos contra o modelo do projeto: `templates/projeto/docs/devops/uso.md` e `templates/projeto/docs/engineering/feature-flags.md`.

- ci: e59b6164a4dcd4fc2e654fa37ca1ea9abfcdd411 verde

Gatilhos: dados-pessoais (receita do evento de uso nas stacks), custo (serviço hospedado por padrão).

## Achados
- A1 (bloqueante) stacks/node-react/pronto.md:32 · Receita do evento de uso pelo logger da stack sem tirar o envelope: no padrão ele grava hora exata em ms, pid e máquina em toda linha, e o filho da requisição leva o id dela. Contraria uso.md:28 (sem id da requisição, sem hora do envelope, só dia).
- A2 (bloqueante) stacks/python/pronto.md:32 · Mesma lacuna: o evento sai pelo formatador estruturado do projeto, que costuma pôr hora exata e id de requisição (filtro de contexto), e a linha não manda tirá-los nem usar log próprio. Contraria uso.md:28.
- A3 (recomendado) stacks/node-react/pronto.md:31 · Flag: o valor padrão só vale "se a leitura falhar"; variável de ambiente nunca falha, e "false" ou "0" lidos como verdade ligam a flag (numa de permissão, libera a todos). Dizer que valor fora do esperado dá o padrão (feature-flags.md:7). Idem python/pronto.md:31.

## Sondas

## Detalhe dos achados
**A1 e A2** (média; dono: o autor do PR). Evidência: `stacks/node-react/pronto.md:32` e `stacks/python/pronto.md:32` mandam emitir o evento com `logger.info(...)` só com os campos permitidos, mas não dizem nada do envelope. O padrão do logger citado na stack de front e back foi conferido na fonte dele (versão 10.4.0 presente na estação): base com pid e nome da máquina, e carimbo de hora em milissegundos em toda linha. No lado de back, o formatador estruturado é o do projeto; com o filtro de contexto usual, ele põe hora e id da requisição. Caminho de ataque: quem lê o log (operador, terceiro de suporte, vazamento do arquivo) cruza a hora exata ou o id do evento com a linha de acesso da mesma requisição, que tem IP e usuário. Assim o evento "sem dado de pessoa" vira registro de qual pessoa usou qual função, quando e com que resultado. É exatamente o que `uso.md:20-21` e `uso.md:28` proíbem e o que o A1 do P3 fechou no modelo. A receita da stack é o caminho que o projeto copia, e seguida ao pé da letra reabre o problema. Correção mínima (P), uma frase em cada linha `- Uso:`: o evento sai num logger próprio, criado sem carimbo de hora (só o campo `dia`), sem pid, sem máquina e nunca pelo logger filho da requisição. No back, o mesmo: logger próprio com formatador que emite só os campos permitidos, sem o filtro de contexto da requisição. No teste, `LINHAS["Uso"]` passa a exigir o trecho (por exemplo, "sem hora" ou "logger próprio"), com um caso que reprova sem ele.

**A3** (baixa; dono: o autor do PR). Evidência: `stacks/node-react/pronto.md:31` e `stacks/python/pronto.md:31`. A falha de leitura cobre arquivo ausente e conteúdo inválido, mas não o valor de tipo errado: variável de ambiente é sempre texto, e o teste de verdade comum na linguagem trata "false" e "0" como ligados. O modelo (`feature-flags.md:7`) já diz "valor inválido" dá o padrão; a stack, que é a receita, só fala em falha de leitura. Caminho: erro de configuração, sem atacante externo, que liga uma flag de tipo `permissão` para todos (falha aberta). Correção mínima (P): "aceita só os valores esperados (por exemplo, `true` e `false` exatos, ou o tipo do padrão no JSON); qualquer outro valor, chave ausente ou erro de leitura devolve o valor padrão e vai ao log".

Conferido sem achado:
- Nada pago nem hospedado por padrão: as duas stacks deixam o SDK de flag opcional e só com provedor local, a telemetria opcional com exportador local e "nunca hospedado por padrão". O preview usa só a pasta, e o envio é o artefato do CI já revisado no P4, desligado sem `PREVIEW_PASTA` (no back, vazia por padrão). O teste barra endereço `http(s)://` na seção e exige "nunca hospedado" na linha de uso.
- Campos do evento: os seis das duas receitas (`evento`, `funcao`, `resultado`, `duracao`, `versao`, `dia`) são exatamente os permitidos de `uso.md:9-14`. Nenhum colide com atributo reservado do registro de log da biblioteca padrão do back.
- Flag desligada por padrão e lida na partida: coerente com `feature-flags.md:6-8`.

Testes: `python3 -m unittest tests.test_stacks_entrega` na cópia, 11 testes OK. A suíte inteira roda no CI acima (workflow CI, run 46749780853, `success`, headSha e59b6164).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, `gh` (checks e run), `unittest` e leitura da fonte do logger citado. Fora do PATH (lacuna já registrada): o varredor de segredos dedicado, o de dependências, o SAST e os analisadores de workflow. O diff é só texto e teste, sem dependência nem workflow novo.

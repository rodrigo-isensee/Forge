---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-rotulo-negado
commit: 5a9e70c8b4c5d70fe90c439ca05d26fae80002e7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (E1.4059, PR 1830, FECHAR-ROTULO-LE-NEGACAO)

Etapa E1.4068, por instância que não escreveu o código. Lido o diff inteiro contra a `develop` (`91917c8c..5a9e70c8`, 6 arquivos).

## Achados
- A1 (bloqueante) bin/forge-fechar:840 · motivo que pede o rótulo passa: a lista de palavras de dúvida não tem "precisa", "deve", "contudo", "requer" nem "afrouxa". Reproduzido: 2 corpos assim foram ao merge (rc=0); na base, paravam no passo 5
- A2 (bloqueante) bin/forge-fechar:841 · só a primeira linha do item é lida: motivo quebrado em duas linhas, com a ressalva na segunda, conta como negação limpa. Reproduzido: foi ao merge (rc=0), embora a primeira linha termine com o parêntese aberto
- A3 (recomendado) bin/forge-fechar:839 · o padrão da negação não está preso ao início do item: `- [x] afrouxa-regra aplicar [x] rótulo afrouxa-regra: não se aplica` conta como negação. Reproduzido na função isolada; prender com `^` e o marcador
- A4 (recomendado) bin/forge-fechar:840 · com LC_ALL=C o `[ée]` não casa o `é` de dois bytes, e "não se aplica, porém afrouxa" passa. Reproduzido na função isolada; usar `(é|e)` no lugar da classe

## Sondas
- S1 · - [x] Rótulo `afrouxa-regra`: não se aplica; precisa do rótulo do dono · espera: para no passo 5, sem merge · obtido: rc=0, merge feito
- S2 · - [x] Rótulo `afrouxa-regra`: não se aplica, contudo o dono deve aplicar · espera: para no passo 5, sem merge · obtido: rc=0, merge feito
- S3 · - [x] Rótulo `afrouxa-regra`: não se aplica (motivo longo,<quebra de linha>  mas o dono deve aplicar o rótulo) · espera: para no passo 5, sem merge · obtido: rc=0, merge feito

## Verificação
- Sondas: as três rodaram o `bin/forge-fechar` do head no repositório descartável de `tests/test_fechar.py`, com `gh` falso e a catraca verde; nada real foi juntado.
- ci: 5a9e70c8b4c5d70fe90c439ca05d26fae80002e7 verde
- `gh pr checks 1830`: suíte, instalação, catraca e as duas specs de mutação em `pass`; pendente só `bateria (espera parecer)`. O conteúdo do log da mutação não foi lido (o sandbox nega o host do log); vale a conclusão do job.
- Testes do PR à mão, mais o do gatilho pelo item do corpo em `tests/test_fechar.py`: `Ran 10 tests`, `OK`.

## Os dois arquivos fora da lista do autor
- `docs/fechamento-integrador.md`: necessário, descreve o passo 5 que mudou. Promete que "motivo com ressalva ou que fala em pedir ou exigir, para", e A1 e A2 mostram que o código não cumpre isso.
- `tests/mutantes/fechar-esperar-rotulo.json`: necessário, o trecho antigo deixou de existir. A guarda e o teste são os mesmos, e o mutante novo desliga o mesmo ramo; não perde força.

## Afrouxa alguma regra?
Nenhuma regra de `docs/regras/`, invariante, teste ou catraca é afrouxada: a catraca não muda, está verde sem o rótulo, e o passo 4 segue exigindo-a. O passo 5 do `forge-fechar`, porém, fica menos estrito: corpos que paravam passam a seguir. Para a negação limpa é o que o cartão pede; para A1 e A2 é um afrouxamento de fato, não pedido.

## Parecer
Reprovado por A1 e A2. O cartão libera só a negação na forma do modelo e, na dúvida, manda parar; aqui um item que diz "precisa do rótulo do dono" vai ao merge. A catraca limita o dano, porque barra o que ela mesma detecta, mas o afrouxamento que ela não detecta dependia justamente desse item marcado.

Causa comum: uma lista negativa sobre texto livre, que não fecha com mais palavras. Sugestão: inverter para uma forma fechada, presa ao início e ao fim do item, com o item inteiro lido (linhas de continuação incluídas). A mais simples aceita só `não se aplica`, sem motivo; se o motivo for mantido, o autor precisa de um critério que pare nas três sondas. As sondas entram em `test_na_duvida_para`, e o texto do `docs/fechamento-integrador.md` acompanha a forma escolhida.

O restante está bom: um comportamento só, dentro do teto de tamanho, falha de leitura do `gh` continua parando, título vence o corpo, outro item que pede vence o que nega, e o fragmento do changelog está presente.

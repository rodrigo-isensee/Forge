# Recomendação: quando a catraca pede o rótulo `afrouxa-regra` (CATRACA-ROTULO-SO-AFROUXA)

Pedido v048, etapa E14.690, passo 0 (recomendação ao dono, que decide; o código vem depois). Base lida: `develop` em `ac091284`.
Postura defensiva e estática: catraca rodada localmente em `--modo regras` nos heads dos PRs, sem token, e leitura dos logs do CI.

## 1. Onde a catraca pede o rótulo hoje

Duas famílias de critério, com natureza diferente:

- **Pelo efeito (já detectam afrouxar de verdade):** contagem de testes e de fixtures que cai (`regra_testes`), asserção, skip ou teste vazio no total e por módulo de controle (`regra_testes_enfraquecidos`, `regra_controles_enfraquecidos`), teste existente afrouxado por função, com o renomeado pareado pelas mesmas asserções e valores esperados (`regra_testes_afrouxados`, `mesmas_assercoes` em `tests/catraca.py:812`), invariante, termo ou `dono` retirado e isenção nova em `tests/config.json` (`regras_de_config`), arquivo de regra apagado (`regra_arquivos_de_regras`), hook retirado (`regra_hooks`), entrada nova ou retirada na política (`regra_politica`), teste fora do CI e teto de pulados.
- **Pelo caminho (o único critério que não olha o efeito):** `regra_protegidos` (`tests/catraca.py:1216`) pede o rótulo para **qualquer** mudança num arquivo de `PROTEGIDOS` (`tests/catraca.py:48`) que não seja só comentário ou acréscimo a uma constante monotônica (`acrescimo_inerte`, `tests/catraca.py:1282`); `regra_compilados` faz o mesmo para bytecode. É aqui que uma mudança neutra ou que endurece a ferramenta de controle pede o rótulo.

O CI roda a catraca e o `bin/forge-check` **da base** (`.github/workflows/catraca.yml:49-57`), não do head: um critério novo que confie num parecer continua avaliado pelo código já aprovado. O workflow, porém, vem do head (`on: pull_request`).

## 2. Os casos desta noite

| PR | O que a catraca pediu (local, head do PR) | Afrouxa de verdade? | Com a proposta |
|---|---|---|---|
| 1036 | só `mudança em hooks/conformidade.py` | sim: libera leitura com variável (isenção nova no código) e a fixture `e350-...-bloqueia.json` trocou a entrada bloqueada (`grep ... $P` virou `wc -l ... $P`) | pede (C6 e C7) |
| 1039 | nada (zero violações) | não; o rótulo foi aplicado pelo fluxo, não pela catraca | não pede (já não pedia) |
| 1040 | fixtures de 3711 para 3707, teste apagado, guarda de `hooks/pesado.py` sem mutante | sim: R-TETO afrouxada (decisão do dono 29/11 20:12) | pede (C1, C2) |
| 1042 | nada (`hooks/vigia.py` fora de `PROTEGIDOS`) | não | não pede (já não pedia) |
| 1043 | `mudança em bin/forge-check` e 8 testes "apagados ou renomeados" | sim: o renome inverteu a conferência (`assertIn(BARRADA)` virou `assertNotIn`); a sonda citada deixou de ser barrada (decisão do dono 29/11 20:11) | pede (C2), sem depender do caminho |

Leitura: nas três vezes em que a catraca pediu, havia afrouxamento real; o detector por efeito já o achava em 1040 e 1043. As duas vezes em que não havia (1039, 1042) o pedido veio do fluxo, não da catraca. O ganho da mudança está nas próximas mudanças de ferramenta de controle que endurecem ou só reorganizam, hoje barradas só pelo caminho; e no fluxo, que pede rótulo sem a catraca pedir.

## 3. Recomendação

**R1. Dividir `PROTEGIDOS` em duas camadas.**
- **Núcleo do portão (sempre pede o rótulo, como hoje):** `.github/workflows/`, `.github/rulesets/`, `.github/CODEOWNERS`, `.github/dependabot.yml`, `.githooks/`, `tests/catraca.py`, `tests/neutralidade.py`, `hooks/parecer.py`, `bin/forge_pareceres.py`, `bin/forge_autorizacao.py`, `scripts/arvore-testada.py`, `scripts/conferir-release.py` e a forma compilada (`regra_compilados`). Motivo: decidem se o parecer ou o rótulo valem, quais testes rodam e quem é o dono; o workflow roda do head e pode desligar a própria catraca. Liberar estes por parecer é o parecer validando a si mesmo.
- **Ferramenta de controle (pede só se afrouxa):** `hooks/conformidade.py`, `hooks/_comum.py`, `bin/forge-check`, `bin/forge_tamanho.py`. Passa sem rótulo quando valem C1 a C8 juntos; qualquer falha, ou erro ao conferir, volta a pedir o rótulo (falha fechada).

**R2. Critérios de "afrouxa de verdade" (qualquer um pede o rótulo):**
- C1. Teste ou fixture some na contagem (já existe).
- C2. Teste existente perde asserção, troca valor esperado, ganha pulo ou vira vazio, por função; o renomeado só casa com as mesmas asserções e valores (já existe; 1043 cai aqui).
- C3. Regra protegida retirada: invariante, termo, `dono`, arquivo de `docs/regras/` ou com invariante, hook de `hooks.json` (já existe).
- C4. Isenção nova em configuração: exceção de neutralidade, entrada da política, `custo_permitido`, pulados, teste fora do CI (já existe).
- C5. Módulo de controle enfraquecido (já existe).
- C6 (novo). **Corpus de bloqueio da base preservado:** toda fixture da base de um hook da camada 2 com decisão de bloqueio continua no head com a mesma entrada, os mesmos arquivos e a mesma decisão, casada pelo conteúdo (fora a `descricao`), não pelo nome. 1036 cai aqui.
- C7 (novo). **Diferencial pela base:** o hook **da base** roda sobre cada fixture nova ou alterada do head que espera liberar; se a base bloqueava, é liberação nova (isenção no código) e pede o rótulo. Só código da base executa; a fixture do head é dado. 1036 cai aqui (as `leitura-variavel-*-libera.json`).
- C8. Parecer de segurança `aprovado` com `commit` igual ao head efetivo, validado pelo `forge_pareceres` da base, com uma linha de máquina `afrouxa: não` que lista as guardas mudadas. Para `bin/forge-check`, que não tem corpus de fixtures, C2 e C8 são a única defesa.

**R3. Fluxo:** o autor só marca "Rótulo pedido" e o time só aplica o rótulo quando a catraca local (`--modo regras`) lista violação; sem violação, o corpo diz `Rótulo: sem afrouxamento real (catraca)`, como 1039 e 1042 já dizem. Na `main`, o PR de promoção lista as mudanças da camada 2 que entraram sem rótulo, para o dono ver o que não lhe foi pedido.

**R4 (à parte, não bloqueia esta decisão):** a violação R-QA "guarda mudada sem mutante" (1040) não é afrouxamento, é falta de prova: deveria ser corrigida com o mutante, não liberada pelo rótulo.

## 4. Risco de cada critério

| Critério | Risco | Mitigação ou risco que fica |
|---|---|---|
| R1 (camadas) | Um item da camada 2 passa a decidir parecer ou rótulo sem que alguém o mova para o núcleo | Lista da camada 2 fechada e monotônica (só sai para o núcleo com rótulo); a catraca e o `forge-check` rodam da base |
| C2 (renome pareado) | O renome que acrescenta asserção não casa e pede rótulo (falso positivo); afrouxar para `>=` deixaria trocar uma asserção forte por duas fracas | Manter igualdade; falso positivo custa só o rótulo |
| C6 (corpus preservado) | O executor de fixtures (`tests/test_hooks.py`) mudado para ignorar campos esvazia a fixture sem trocá-la | `test_hooks*` é módulo de controle (C5) e D3; mudança no executor pede rótulo por C2/C5 |
| C7 (diferencial pela base) | Custo de tempo; a base que falha ou estoura o tempo numa fixture; fixture com caminho ou ambiente hostil | Teto de tempo por fixture e no total, sem token no ambiente, falha ou estouro vale como "bloqueava" (pede rótulo) |
| C7 (alcance) | Liberação nova sem fixture: o hook passa a liberar uma entrada que nenhum teste exercita | Não se vê estaticamente; fica com C8 (o revisor procura a família inteira contra o corpus) |
| C8 (parecer no lugar do rótulo) | O time aprova a própria mudança de controle; parecer errado ou induzido por texto no PR | Só na camada 2; o rótulo do time já vale na develop depois das três revisões (DECISÃO DO DONO 29/11 05:37); na `main`, R3 mostra ao dono; o parecer é validado pela base |
| `bin/forge-check` na camada 2 | É o maior arquivo de controle, sem corpus de fixtures: afrouxamento em caminho sem teste passa só com C8 | Alternativa conservadora: manter `bin/forge-check` no núcleo até ter corpus (decisão do dono) |

## 5. O que o dono decide

1. Aprova a divisão em camadas e a lista de cada uma (R1), com ou sem `bin/forge-check` na camada 2.
2. Aprova C6 e C7 como os critérios novos de afrouxamento para os hooks da camada 2.
3. Aceita C8 como o que substitui o rótulo na camada 2 (risco que fica: liberação sem fixture vista só pelo revisor).
4. R3 e R4 como cartões à parte.

Mudar isto afrouxa a catraca: o PR do código leva o destaque `[afrouxa-regra` no título, e o código pede, ele mesmo, o rótulo (`tests/catraca.py` é núcleo).

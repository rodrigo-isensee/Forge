---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-cita-trecho
commit: 37bf048ae2b84ffeeea15d1e4dc226e3d0f928d5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1256, texto do comando citado na recusa, E1.641)

Primeira rodada. Escopo: o trecho do dono (5d5af2b9) em `hooks/_comum.py` (`mascarado`, `palavras_da_entrada`, `citacao`, a cauda no `falhar_fechado`, no `barrar_sem_versao` e no `prazo_vencido`) e em `hooks/conformidade.py` (`Guarda.barrar` e as três recusas do `principal`), mais as fixtures e o teste do item.

- ci: 37bf048ae2b84ffeeea15d1e4dc226e3d0f928d5 run 47582512743 success (10 partes da suíte, passos, verificações longas, pareceres, python 3.14, instalação, teto de pulados); run 47582512723 success (`catraca (conferência)`); o check da catraca que espera o rótulo `afrouxa-regra` dos hooks fica pendente porque o rótulo é do dono e ainda não está no PR: não reprova este parecer
- depois do head só entraram pareceres (f176e622 QA, 6dd785ea review), sem código
- local: `tests.test_hook_conformidade_trecho`, 11 testes OK no 37bf048a

## Gatilhos
Gatilhos: controle do Forge (hook de conformidade, texto da recusa), dado vindo de entrada livre (comando e caminho da ferramenta)

## Achados
- A1 (recomendado) hooks/_comum.py:2615 · a cauda tokeniza o comando inteiro (0,37 µs/caractere: 1 MB 0,39 s, 5 MB 1,85 s) fora de vigia no prazo_vencido (_comum.py:3037), gastando a folga de 1,5 s até o corte de 10 s, e no barrar (conformidade.py:1890) fora do except PrazoVencido

## Sondas

## Detalhe dos achados
**A1 (recomendado, baixa).** Evidência: `palavras_da_entrada` faz `PALAVRA_DO_CORPO.findall(comando)` sobre o texto todo (`hooks/_comum.py:2615`) e `citacao` mascara e junta todas as palavras antes de cortar em 50 (`hooks/_comum.py:2621`). Medida local (`citacao(palavras_da_entrada(...))`, entrada de palavras curtas e de `A=b`): 100 mil caracteres 0,03 s, 1 milhão 0,31 a 0,39 s, 5 milhões 1,55 a 1,85 s; linear, sem retrocesso na expressão. Dois pontos onde isso pesa: (1) em `prazo_vencido` a cauda roda depois do prazo e dos dois vigias de 0,5 s, sem vigia próprio, consumindo a folga de 1,5 s que o A5 do #888 reservou para a saída do processo; se passar do `timeout` de 10 s, o Claude Code libera a chamada que o hook ia recusar; (2) em `Guarda.barrar`, a cauda é calculada fora do `try/except PrazoVencido` que protege o texto e o registro (`hooks/conformidade.py:1883-1889`, "a recusa já está decidida"), então o vigia que vence nela leva a recusa já decidida ao `prazo_vencido`, que só recusa onde `recusa_no_prazo` manda. Caminho de ataque: um agente (ou texto injetado nele) manda um comando muito grande que chega ao prazo, sob carga; o limite de saída do modelo deixa a entrada realista abaixo de 1 MB, por isso baixa. Correção mínima: parar a tokenização ao juntar `TETO_DO_TRECHO` caracteres (`PALAVRA_DO_CORPO.finditer` com corte, que preserva a mesma divisão de palavras e a máscara de `NOME="a b"`; cortar o texto antes do `findall` não serve, porque abre a aspa e expõe o resto do valor) e, no `barrar`, calcular a cauda dentro de `try/except PrazoVencido` com `""` como queda. Esforço P. Dono: o dono do Forge (hooks/ é travado; patch como o 5d5af2b9), com teste do `qa-engineer` (entrada de 1 MB: cauda igual à de hoje e custo abaixo de 10 ms).

## Análise do que o brief pede (sem achado)
- **Vazamento de segredo:** `mascarado` troca o valor de `NOME=valor` (inclusive `NOME="a b"`, uma palavra só) e o corpo de token do GitHub; `curl -H "Authorization: Bearer …"`, `-p<senha>` e credencial em URL saem sem máscara (sondado). Não há canal novo: a recusa vai ao stderr da mesma chamada, que o agente e o usuário já veem com o `tool_input`, e o `registrar_recusa` grava grupo e alvo, nunca o texto (`hooks/conformidade.py:1781`). Sem caminho de ataque, sem achado.
- **Injeção no texto que o agente lê:** o trecho é o próprio comando ou caminho do agente, até 50 caracteres, entre crases com a crase interna trocada por `'`; a cauda vem depois do corte de 200 do `mensagem`, então o `Corrigir:` verdadeiro nunca some e um `Corrigir:` forjado fica dentro da citação (fixture `hook-msg-segmento-corrigir-forjado-bloqueia`).
- **Caracteres de controle:** `INVISIVEIS` (`hooks/_comum.py:33`) tira Cc, Cf, Zl e Zp (bidirecionais, NEL, U+2028 inclusos; sondado); surrogate isolado sai como `\udc80` porque o stderr do Python usa `backslashreplace` (sondado), sem quebrar a saída.
- **Nenhuma recusa deixa de recusar:** toda troca mantém `bloquear` (saída 2) com o mesmo motivo; o texto do `barrar` perdeu só a condição de caber em 200, e a cauda vai depois; `palavras_da_entrada` não lança com entrada sem forma (`test_entrada_sem_forma_nao_cita_nem_quebra`). O único caminho de troca é o tempo do A1.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff `d7841adc..37bf048a` em `hooks/`, sondas locais da `citacao` (tempo e máscara) em arquivo temporário, o módulo `tests.test_hook_conformidade_trecho`, `gh run view` das runs do head. Sem suíte completa nem mutação local (a mutação é do CI). Varredura de segredos não se aplica (diff sem configuração nem credencial).

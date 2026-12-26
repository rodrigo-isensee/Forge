---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promove-dependencias
commit: c9ce93d834234ee86efc3ed974ef8434c17f6a67
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-atalho-promove-dependencias (E1.3990, PR 1820, corte K4)

- ci: c9ce93d834234ee86efc3ed974ef8434c17f6a67 verde

Aprovado, com um achado recomendado, de disponibilidade. Li o diff de `001483881` a `c9ce93d83` e, sem mudança neste PR, o caminho do `deps --selar` em `bin/forge-copia`.

**Afrouxamento real: não.** Nenhuma conferência muda. O que muda é quem chama: a promoção, que era só à mão, passa a rodar sozinha, como o desenho da D2 previa.

## Gatilhos
Gatilhos: comando fora do sandbox sobre pasta que o agente escreve, dependência de terceiros reaproveitada entre cópias, remoção de arquivo.

## Achados
- A1 (recomendado) scripts/jarvis:234 · espera com arquivo esparso enorme prende a promoção até o teto de 300 s em toda passada, com a trava de limpeza comum a todos os projetos (reproduzido com teto menor). Nada a apaga, e a limpeza dos outros é recusada nesse tempo. Correção: teto de 60 s no laço.

## Sondas

## Detalhe dos achados
**A1.** Severidade baixa · esforço P · dono: tech-lead.
- **Evidência:** `scripts/jarvis:234` dá 300 s a cada passada. A trava `limpeza.trava` é uma só por usuário (`bin/forge-copia:1634`) e fica presa durante a conferência, que lê cada arquivo inteiro (`:404`, `:465`) sem limite de tamanho.
- **Sonda:** espera íntegra mais um arquivo de 8 TiB com 0 blocos no disco, com `FORGE_LIMPEZA_TETO=8` e a promoção do fechar. O registro ficou só com `rc=124`, a trava apareceu presa em 33 de 38 leituras, a espera continuou no lugar e nenhum modelo nasceu. No laço de 300 s não medi: é a mesma chamada com teto maior.
- **Caminho de ataque:** um agente do projeto A, no sandbox, deixa essa espera em `.forge/deps-espera`. Com o intervalo padrão, a trava fica presa até 300 s a cada 900 s enquanto a sessão de A durar. Nesse tempo, a limpeza do projeto B sai recusada ("outra limpeza em curso"). O corte vem antes do veredito, então a espera não é recusada, não vence, e as que vêm depois dela na ordem não são lidas.
- **Por que não bloqueia:** não há ganho de dado nem de privilégio, e o mesmo agente já pode encher o disco direto. A limpeza de B roda na passada seguinte.
- **Correção mínima:** 60 s no laço, com o teste do teto e o mutante dele. A trava passa a ficar presa no máximo 60 s a cada 660 s. O limite de tamanho por espera em `bin/forge-copia`, que faria a recusa apagá-la, fica para cartão.

## Perguntas do brief
| Pergunta | Resultado | Evidência |
|---|---|---|
| Link no lugar da pasta de espera | nada roda e o alvo fica intacto | `scripts/jarvis:221`; teste `test_sem_espera_de_verdade_nao_chama_nem_avisa` e sonda com a ferramenta real |
| Troca entre conferir e usar | recusada com `rc=1`, alvo intacto | sondas: `deps-espera` e depois `.forge` trocadas por link entre o teste do atalho e a ferramenta, que abre cada nível sem seguir link (`bin/forge-copia:760`) |
| Plugin usado | só o da pasta do atalho, nunca de um repositório de trabalho | `scripts/jarvis:194-198` |
| Interpretador e ambiente | o modo isolado (`-I`) ignorou o módulo falso posto na raiz do projeto e no caminho de módulos do ambiente; o git da ferramenta roda com ambiente limpo | `scripts/jarvis:225`, `bin/forge-copia:1024`; sonda |
| Registro | pasta de estado fora do sandbox, só do dono, link recusado, nome de espera com escape gravado escapado | `scripts/jarvis:220-225`; testes do registro e sonda |
| Código da sessão e tetos | não mudam; no fechar, só o que sobra do teto | `scripts/jarvis:186-188`; testes do teto |

O interpretador vem do PATH de quem abriu o atalho, como nas chamadas vizinhas. Não é superfície nova.

## Conteúdo da espera que vira modelo
- **O risco existe e é o que o dono aceitou na D2 (14/12 13:13, opção a).** Na sonda, troquei um arquivo da espera, refiz o manifesto de forma coerente, e a espera virou modelo. O desenho `copia-leve-disco.md` descreve esse resto na própria opção escolhida.
- **O que este PR muda nele:** o modelo adulterado passa a nascer sem ninguém rodar o comando. Isso já estava no desenho decidido, em que o atalho promove.
- **Alcance:** as cópias do mesmo projeto, com a mesma chave, criadas com `--instalar`. Outro projeto não recebe, porque a âncora é por projeto (`bin/forge-copia:544`). Fora do sandbox, nada do conteúdo é executado na promoção.
- **Hoje:** a espera automática segue desligada (`bin/forge-copia:682`). Até o K3, só há espera antiga ou posta à mão.

## Limite conhecido, sem ser achado
O fechar mata a promoção em curso. Se o corte cair entre a gravação da âncora `.novo` e o rename (`bin/forge-copia:998`), a chave fica presa e as cópias instalam a própria. Vi isso por leitura, sem reproduzir. É disponibilidade, e a limpeza dessa sobra já está no desenho (P4.5).

## Execução
- `tests.test_jarvis_promove_dependencias` no head: 14 testes, OK.
- Sete sondas em pasta temporária, com HOME e estado próprios e a `forge-copia` real.
- CI do head: suíte (10 partes), instalação, catraca e as duas specs de mutação verdes; só `bateria (espera parecer)` pendente.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale o da D2. Não verificado: promoção num projeto real, fora do sandbox. Revisão estática, testes e sondas; não rodei varredura de segredo nem de dependência, porque o diff não toca segredo, dependência nem workflow.

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-conferir-spec-do-arquivo
commit: f883757d41d1a44f206074b9e8bb32d1df988709
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1678, conferir as specs do arquivo tocado)

Etapa E1.3454. Lido: `4a1ecb57..f883757d`, em `bin/forge-mutante`, nos testes e nas specs de mutação.

**Afrouxamento real: não.** Em 120 rodadas comparadas com a ferramenta da base (60 repositórios sorteados, nos dois modos), nenhuma entrada que a base recusava passou a sair 0. As isentas e o id repetido das specs do diff seguem conferidos. T4 e M8 mudaram só o trecho vigiado, com a mesma guarda e o mesmo teste.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-mutante`, que a catraca e o `bin/forge-abrir-pr` usam).

## Achados
- A1 (recomendado) bin/forge-mutante:1398 · não explorável: a spec alheia com JSON fundo demais ou inteiro de 60 mil dígitos sai 2 sem o nome dela, ao contrário do que a ajuda promete (reproduzido). Falha fechada. Pegar também RecursionError e ValueError do `json.loads` e pôr o nome.
- A2 (recomendado) bin/forge-mutante:1308 · não explorável: sem `--rev`, a spec com nome fora do UTF-8 some em silêncio e a saída é 0 (reproduzido); com `--rev HEAD`, o modo do forge-abrir-pr, sai 2. Já era assim nas specs do diff. Recusar o nome que não decodifica.
- A3 (recomendado) bin/forge-mutante:1405 · não explorável: o nome da spec sai cru na mensagem; quebra de linha ou ESC no nome forja uma linha "conferidas" na tela (reproduzido). O rc segue 1 ou 2. Vale também nas linhas 1398 a 1402. Passar o nome por `sem_controle`.
- A4 (recomendado) bin/forge-mutante:1321 · não explorável: com `--rev HEAD`, cada spec é lida do commit por um processo e relida em `ids_repetidos`: 24 e 25 s, contra 15 e 13 s na base, com 2055 specs. O PR só cita 1,7 s, da árvore. O forge-abrir-pr corta em 300 s. Guardar a 1.ª leitura.

## Sondas

## Ataques do brief
Sondas locais em repositório descartável, com a spec alheia já na base e o diff tocando o arquivo dela. Resultado igual nos dois modos, salvo onde digo.

| Ataque | Resultado |
|---|---|
| Spec com mais de 64 KiB e spec de 50 MB | rc 2 com o nome |
| Fora do UTF-8, `\r` solto, JSON quebrado | rc 2 com o nome |
| JSON fundo demais, inteiro enorme | rc 2 sem o nome (A1) |
| `arquivo` com `..`, absoluto, com `./` ou com ESC | rc 2 com o nome; o caminho de fora não é lido e o valor não é ecoado |
| Link no lugar da spec, para fora, quebrado ou para dispositivo sem fim | rc 2 com o nome; na árvore o link não é seguido, no commit só o texto dele é lido |
| Arquivo vigiado trocado por link | rc 1 |
| Só a permissão do arquivo muda, spec já velha | rc 1 |
| Quebra de linha e ESC no nome da spec | rc 1 ou 2, mensagem crua (A3) |
| Nome da spec fora do UTF-8 | árvore: rc 0, some (A2); commit: rc 2 |
| Spec em subpasta, com extensão em maiúsculas ou com `tests/mutantes` virando link | rc 0; fora do formato de spec, igual à base |
| Legítimos: arquivo não tocado; arquivo tocado com o trecho intacto | rc 0 |

## Detalhe dos achados
Os quatro têm severidade baixa ou informativa, esforço P e dono `tech-lead` (autor). Quem os provoca precisa pôr uma spec malformada ou de nome estranho no repositório, e não ganha acesso nem aprovação: a conferência é um aviso antecipado do autor. No A2, o único com saída 0, o `forge-abrir-pr` recusa a mesma spec porque lê o commit. A2 e A3 já existiam para as specs do diff; o PR os estende às alheias. O A4 é custo, não ataque.

## Provas
- CI do PR no head: suíte em 10 partes, mutação das quatro specs, instalação e verificações longas verdes.
- Local: `Conferir` e `ConferirTrechoDoDono`, 28 testes, OK. A suíte inteira e a mutação não rodaram aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura e sondas locais; nenhuma varredura automática foi rodada, porque o diff não traz dependência, segredo nem workflow.

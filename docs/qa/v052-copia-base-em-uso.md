---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-base-em-uso
commit: 1e9124a9a1797ba5945e9f8152f3890e9cbd8d22
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-29
---
# QA: v052, E900.833 (PR 1961), revalidação do delta

O delta de `9a2dba11d0c98175170def817574c491624bff4c` a `1e9124a9a1797ba5945e9f8152f3890e9cbd8d22` resolve os ajustes pedidos nas revisões e não abriu achado. A procura lê cada pasta uma vez, a corrente longa chega à base, o nome hostil sai escapado, a base ausente não é mais dita "no lugar" e a receita manda rodar o git da cópia dentro do sandbox. Os três achados abaixo são do parecer anterior (E900.816), ficaram fora deste delta e estão nas ideias.

- ci: 1e9124a9a1797ba5945e9f8152f3890e9cbd8d22 verde

## Achados
- A1 (recomendado) bin/forge-copia:2741 · do parecer anterior: com pacote da base ausente, o primeiro caminho falha; o limpar sai 2 (bad object HEAD) e sugere permissão ou .gitattributes. A cópia fica inteira. A recusa não diz para soltar antes pelo terceiro caminho.
- A2 (recomendado) bin/forge-copia:2742 · do parecer anterior: em worktree de repositório fora da pasta das cópias, .git é arquivo e o .git/objects/info/alternates citado não existe. Nada se perde e a recusa continua; o texto não manda ir ao repositório dono.
- A3 (recomendado) bin/forge-copia:2807 · do parecer anterior: cópia atrás de link de pasta, dentro da pasta das cópias e com destino fora dela, não é vista: o --desligar sai 0 e o fsck dela sai 10. O clone da ferramenta recusa esse destino; o --help não cita link.

## Critério → teste → resultado
Critérios da etapa E900.833. `M:` é `tests/test_copia_base_em_uso.py` (16 testes, OK no head); `E:` é sonda minha, com pasta pessoal, pasta de estado e pasta das cópias descartáveis.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópias que se citam | M e E: 8 e 60 cópias, todas entre si | uma só lê direto da base; nenhuma lê | passou: sai 2 com todas; sem a base citada, sai 0 |
| Corrente longa | M e E: 5000 pastas, 100 cópias | além do limite de recursão; corrente em anel | passou |
| Nome e texto hostis | M e E: CR, ESC, U+2028, U+202E, byte fora de UTF-8, byte nulo, aspas, gitdir, FIFO | nenhum caractere cru nem linha forjada | passou |
| Base ausente | M e E | com dependente e sem dependente | passou: sai 2 com "já não existe" e cópia igual; sem dependente, sai 0 |
| Recusa não toca a cópia | E: conteúdo de duas cópias antes e depois | 2 dependentes | passou |
| Primeiro caminho (`limpar`) | E: item não acabado | recusa do `limpar` | cópia inteira; a remoção de item acabado não foi reensaiada, o `limpar` não muda no delta |
| Segundo caminho (`repack`) | M | base boa | passou |
| Terceiro caminho (`--refetch`) | M | base estragada | passou |

## Resultado real
- **Tempo na sonda, máquina carregada:** 60 cópias que se citam, 0,1 s; 5000 pastas em corrente com 100 cópias, 1,6 s; a mesma corrente em anel, 1,7 s.
- **Ordem da procura:** a pilha visita as pastas citadas em outra ordem que a recursão. Muda no máximo o motivo escrito (nome puro ou "não li") quando a cópia cita a base e uma pasta ilegível; ela segue contada como dependente nos dois casos.
- **Desvio da sonda:** o filtro por nome pegou um teste herdado de `tests/test_forge_copia_base.py`, que falhou porque a minha classe cria a base antes dele. É da sonda, não do código.

## Provas
- **CI do head:** `gh pr checks 1961`, todos concluídos e verdes (10 partes da suíte, `bateria (python 3.14)`, três specs de mutação); pendente só `bateria (espera parecer)`. O log bruto não foi lido.
- **Cobertura da mutação:** `bin/forge-mutante --cobertura --base 452dacc9`, rc 0. Com `--base 9a2dba11`, rc 1 só pela linha `apagada` da condição do ciclo (`real in vistas`), reescrita como o filtro de `bin/forge-copia:2777`, que tem mutante declarado. Sem guarda nova descoberta.
- **Mutantes trocados:** os de ciclo, de dependência por outra pasta e do ilegível foram reescritos para o código novo e barram a mesma coisa. A mutação não rodou à mão; é a do CI.
- **Vermelho antes do verde** (`bin/forge-testes --vermelho`):

```
vermelho: base=9a2dba11d0c9 head=1e9124a9a179 módulos=test_copia_base_em_uso (restrito por --modulos)
contagem: não prova (passa na base)=11; prova (asserção)=4; prova (exceção)=1
```

Provam: base ausente, frase do sandbox, cópias que se citam, corrente longa e nome hostil.

afrouxamento real: não. Nenhuma guarda, recusa ou asserção sai: o que não se lê segue contando como dependente, o ciclo segue cortado e os testes só ficam mais estritos.

Não verificado: repositório nu, submódulo, clone em curso e cópia fora da pasta das cópias, que o `--help` declara fora.

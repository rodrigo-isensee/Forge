---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-previo-lento
commit: cbe095f559d1b38aff8311ae8bb24ae4a0308c0f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (PR 1841, cartão BRIEF-GERAR-E-PREVIO-LENTOS, E1.4148)

Lido: o diff próprio da branch sobre a `develop` (`e83d54cd5`): `bin/forge-check` (+26 -3), o teste, a lista de mutantes e o fragmento. Instância que não é a autora.

## Parecer
Aprovado. O filtro só tira da volta conferidas que o caminho inteiro também recusaria. A prova é por leitura do código, caso a caso; os testes a confirmam nos casos deles.

Seja `J` o merge-base da base com o head, `C` uma conferida que já está na base, e `n` o arquivo que aciona o filtro: muda de `J` ao head, não é livre e é `codigo` pelo nome.

1. **Caso geral.** Como `C` é ancestral da base, o merge-base da base com `C` é o próprio `C`. O merge simulado de `arquivos_divergentes` tem então um lado igual à sua base e devolve a árvore de `J`, sem conflito. O que diverge é o diff de `J` ao head, e `n` está nele. `n` nunca entra em `leves`, porque é `codigo` em qualquer intervalo, e na conferência não há domínio nem dispensados que o tirem. Recusa certa.
2. **Saída antecipada do `commit_vale`** (código desfeito para o conteúdo de `C`, em que `n` some do diff de `C` ao head). Se `C` é diferente de `J`, `trouxe_a_base` é verdadeiro e a comparação vai ao merge simulado, que recusa pelo item 1. Se `C` é `J`, `n` está no diff direto e a saída antecipada não ocorre. O teste cobre o primeiro caso.
3. **Merge da base na branch.** `J` avança e o diff de `J` ao head segue sendo só o da branch. Com mais de um merge-base, o filtro e o `arquivos_divergentes` fazem a mesma chamada, na mesma ordem, e o item 1 não exige que `C` seja ancestral de `J`.
4. **Volta.** A conferida da própria branch não está na base e segue comparada uma a uma; o teste cobre a que vale e a que a volta desatualiza. Se a conferida da branch já entrou na base por merge, vale o item 1; se entrou por squash, ela não é ancestral e fica na volta.
5. **Branch sem diff próprio**, ou só com arquivo livre, ou só com arquivo cuja classe depende do conteúdo: nenhum `n`, ficam todas, caminho de antes.
6. **Git que falha.** No filtro (`merge-base`, `diff` ou `rev-list`), ou sem head ou sem base, ficam todas. Dentro do `commit_vale`, a falha já era recusa, nunca aceite; tirar `C` não troca um aceite por recusa nem o contrário.
7. **Mensagem e saída.** O motivo de cada recusa não era impresso; a linha final não depende de quais conferidas foram comparadas.
8. **`codigo_pelo_nome` no `classes_do_intervalo`.** A condição nova só difere da antiga no `.md` ou `.txt` de pasta de `SEM_FORMA` fora de `TEXTO`, que antes passava por `leve` e terminava em `codigo` de todo modo. A classe final é a mesma, e o manifesto segue no ramo da versão.
9. **`pr` sem `--previo`.** `conferencia_do_head` não mudou: sem `--previo`, a conferência que falta segue reprovando; com ele, segue virando aviso. O filtro atua igual nos dois.

afrouxamento real: não. Nenhuma conferida passa a valer: o filtro só retira candidatas, e a violação só some quando uma candidata restante vale pelo mesmo `commit_vale`. O único erro possível seria recusar a mais, e os itens 1 a 6 o excluem. Nenhuma regra, asserção ou guarda saiu.

Regras de leitura: nomes, tamanho (dentro do teto por item), fonte única da classe pelo nome, critério de reversão no corpo do PR e fragmento presentes. O teste conta chamadas ao git, não segundos, e compara o veredito com o do caminho inteiro.

Rodado no clone de revisão: `tests.test_previo_lento` e `tests.test_pre_envio_brief`, 45 testes, OK. A mutação da spec é a do CI, verde; não a repeti aqui. As medidas de tempo e a amostra de PRs reais são do autor, não refeitas.

- ci: cbe095f559d1b38aff8311ae8bb24ae4a0308c0f verde
Fora `bateria (pareceres)`, `bateria` e `catraca` (PARECER-LE-O-CI): suíte 10/10, instalação, verificações longas e mutação verdes no head.

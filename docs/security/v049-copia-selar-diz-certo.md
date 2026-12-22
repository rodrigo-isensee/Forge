---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-diz-certo
commit: 3f64137bfeb77d7f5f0741ac00e643b3d035c2f5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (E1.3395, PR 1664)

- ci: 3f64137bfeb77d7f5f0741ac00e643b3d035c2f5 verde

Aprovado, sem achado. O PR muda o que o `deps --selar` diz e o que a prévia lê. Nenhuma guarda saiu, e nenhuma recusa anterior à âncora virou promoção.

Lido: o diff `de2284e2..3f64137b` de `bin/forge-copia`, os testes e os mutantes, mais o que ele toca (`abrir_sem_link`, `gravar`, `travar`, `conferir_espera`, `do_modelo`).

## Gatilhos
Gatilhos: controle do Forge (classe C), comando que roda fora do sandbox, âncora que dá confiança às cópias.

## Achados

## Sondas

## Detalhe dos achados
Respostas às perguntas do brief:

- **A prévia segue sem escrever:** sim. Com `--seco`, as pastas são abertas por `abrir_se_ha` (`bin/forge-copia:840`), que não cria nada, e `prever` (`:856`) só faz `lstat`. `promover` e `marcar_uso` ficam no outro ramo (`:945` e `:946`). Testes: `test_seco_que_promoveria_nao_escreve_nem_le_a_pasta_corrente` e a fotografia antes e depois em `preve`.
- **A prévia segue sem seguir link (P2.6):** sim. Cada nível abre pelo fd do de cima com `O_NOFOLLOW` (`:725`), e só a pasta que falta é tolerada. Link em `deps` ou na pasta das âncoras sai com código 1 e o motivo da execução (`test_seco_preve_a_pasta_que_e_link`). Pasta ausente vira `None`, e `ha` (`:829`) devolve falso antes do `lstat`, sem olhar a pasta corrente.
- **`promovida` sem a `.uso` nova não esconde recusa:** `marcar_uso` (`:866`) só roda com `motivo is None`, isto é, depois da conferência, do rename da espera e do rename da âncora. O `try` dela cobre só a marca; o erro de `promover` continua saindo como `recusada`. A falha da marca aparece na mesma linha, como aviso, com o texto do erro escapado.
- **Não faz valer modelo que não devia:** quem usa o modelo (`do_modelo`, `:528` em diante) exige o modelo e a âncora e confere contra ela; nenhum código lê a `.uso` para dar confiança. Antes do PR, o modelo já valia nesse caso, e a saída é que dizia o contrário.
- **As recusas anteriores à âncora não mudaram:** `ocupada` (`:848`) tem a mesma condição e o mesmo motivo de antes (P2.7). A ordem do P2.8, a âncora feita da lista conferida (P2.4), o `O_EXCL` da `.novo` e a recusa de outra montagem (P2.9) estão iguais. Teste novo: `test_ancora_que_nao_grava_segue_recusada`.

Limites, sem caminho de ataque:
- A prévia não pede a trava, então o estado pode mudar entre ela e a execução. A execução refaz todas as conferências, e a prévia não autoriza nada.
- Se a `.uso` velha não sai, a idade contada pela limpeza futura (P4) fica errada. O efeito seria apagar um modelo cedo e a cópia instalar a própria; o corpo do PR já leva ao P4 o modelo sem a marca.

Execução: a classe `Promover` de `tests/test_forge_copia_deps.py` rodou no head, 24 testes, OK. No CI do head (`gh pr checks 1664`), a suíte, a instalação e as três specs de mutação do diff passaram; 5 checks foram pulados (4 do push na develop e a cobertura informativa) e só a `bateria` está pendente, à espera do parecer. Não rodei mutação local.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale a D2. Ferramentas: revisão estática manual e os testes citados. Não usei varredor automático; o diff não toca workflow nem acrescenta dependência.
